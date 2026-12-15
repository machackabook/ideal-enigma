import io
import json
import pathlib
import tempfile
import unittest
import zipfile

from runtime.omnivoid import ArchiveRejected, OmniVoid, StreamReader

class ShortReader:
    def __init__(self, payload, width=7):
        self.stream = io.BytesIO(payload)
        self.width = width
    def read(self, size=-1):
        if size < 0:
            size = self.width
        return self.stream.read(min(size, self.width))

def make_zip(entries):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, content in entries.items():
            archive.writestr(name, content)
    return buffer.getvalue()

class OmniVoidContracts(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.temp.name)
        self.engine = OmniVoid(self.root / "store")

    def tearDown(self):
        self.temp.cleanup()

    def test_stream_reader_handles_short_reads(self):
        payload = b"abcdefghijk" * 100
        reader = StreamReader(ShortReader(payload), len(payload))
        self.assertEqual(b"".join(reader.iter_chunked(31)), payload)
        self.assertEqual(reader.remaining, 0)

    def test_absorb_preserves_objects_and_indexes_code(self):
        payload = make_zip({
            "package.json": json.dumps({"name": "sample", "scripts": {"test": "node test.js"}}),
            "test.js": "console.log('ok')",
            "theme.css": "body { color: red }",
            "assets/icon.bin": b"\x00\x01\x02",
        })
        manifest = self.engine.absorb_stream(ShortReader(payload), len(payload), "Sample App")
        app_id = manifest["app_id"]
        self.assertEqual(manifest["languages"]["JavaScript"], 1)
        files = {row["path"]: row for row in manifest["files"]}
        self.assertFalse(files["theme.css"]["functional_index"])
        self.assertEqual(files["theme.css"]["kind"], "asset")
        self.assertTrue(files["test.js"]["functional_index"])
        self.assertEqual(files["test.js"]["kind"], "source")
        self.assertEqual(files["assets/icon.bin"]["kind"], "binary")
        self.assertTrue((self.root / "store/apps" / app_id / "files/theme.css").is_file())
        self.assertTrue(self.engine.verify_app(app_id)["verified"])
        self.assertIn("npm:test", self.engine.inspect_app(app_id)["capabilities"])

    def test_alias_requires_explicit_trust_and_exact_digest(self):
        payload = make_zip({
            "package.json": json.dumps({"scripts": {"test": "node test.js"}}),
            "test.js": "process.exit(0)",
        })
        manifest = self.engine.absorb_stream(io.BytesIO(payload), len(payload), "trusted-app")
        app_id = manifest["app_id"]
        self.engine.add_alias("test-app", app_id, "npm:test")
        with self.assertRaisesRegex(ValueError, "not trusted"):
            self.engine.call_alias("test-app")
        with self.assertRaisesRegex(ValueError, "does not match"):
            self.engine.trust_app(app_id, "0" * 64)
        self.engine.trust_app(app_id, manifest["archive_sha256"])
        self.assertEqual(self.engine.trust["trusted"][app_id], manifest["archive_sha256"])

    def test_verify_detects_modified_app_tree(self):
        payload = make_zip({"entry.js": "console.log('original')"})
        manifest = self.engine.absorb_stream(io.BytesIO(payload), len(payload), "mutable-tree")
        app_id = manifest["app_id"]
        extracted = self.root / "store/apps" / app_id / "files/entry.js"
        extracted.chmod(0o600)
        extracted.write_text("console.log('tampered')", encoding="utf-8")
        receipt = self.engine.verify_app(app_id)
        self.assertFalse(receipt["verified"])
        self.assertIn("tree:entry.js", receipt["failures"])

    def test_path_traversal_rejected_without_registry_mutation(self):
        payload = make_zip({"../escape.txt": "outside"})
        with self.assertRaises(ArchiveRejected):
            self.engine.absorb_stream(io.BytesIO(payload), len(payload), "bad-app")
        self.assertEqual(self.engine.list_apps(), [])
        self.assertFalse((self.root / "escape.txt").exists())

    def test_high_compression_ratio_rejected(self):
        payload = make_zip({"huge.txt": "A" * (1024 * 1024)})
        with self.assertRaises(ArchiveRejected):
            self.engine.absorb_stream(io.BytesIO(payload), len(payload), "bomb-app")
        self.assertEqual(self.engine.list_apps(), [])

    def test_unzip_all_never_overwrites_existing_folder(self):
        downloads = self.root / "Downloads"
        downloads.mkdir()
        (downloads / "one.zip").write_bytes(make_zip({"folder/file.txt": "content"}))
        (downloads / "one").mkdir()
        result = self.engine.unzip_all(downloads)
        self.assertEqual(result[0]["status"], "skipped-existing")
        (downloads / "two.zip").write_bytes(make_zip({"folder/file.txt": "content"}))
        result = self.engine.unzip_all(downloads)
        self.assertEqual(result[1]["status"], "extracted")
        self.assertEqual((downloads / "two/folder/file.txt").read_text(), "content")

    def test_nested_project_root_is_discovered(self):
        payload = make_zip({
            "repo/package.json": json.dumps({"scripts": {"test": "node test.js"}}),
            "repo/test.js": "console.log('nested')",
        })
        manifest = self.engine.absorb_stream(io.BytesIO(payload), len(payload), "nested-project")
        self.assertEqual(manifest["capabilities"]["npm:test"]["cwd"], "repo")

    def test_unzip_all_reports_rejected_archives_and_continues(self):
        downloads = self.root / "Downloads"
        downloads.mkdir()
        (downloads / "bad.zip").write_bytes(make_zip({"../escape.txt": "outside"}))
        (downloads / "good.zip").write_bytes(make_zip({"safe.txt": "inside"}))
        results = self.engine.unzip_all(downloads)
        statuses = {row["archive"]: row["status"] for row in results}
        self.assertEqual(statuses["bad.zip"], "rejected")
        self.assertEqual(statuses["good.zip"], "extracted")
        self.assertFalse((self.root / "escape.txt").exists())
        self.assertEqual((downloads / "good/safe.txt").read_text(), "inside")

    def test_dependency_status_lists_scriptures_installers(self):
        dependencies = self.root / "scriptures" / "dependencies"
        dependencies.mkdir(parents=True)
        (dependencies / "install-termux.sh").write_text("plan", encoding="utf-8")
        status = self.engine.dependency_status(dependencies)
        self.assertTrue(status["available"])
        self.assertEqual(status["entries"], ["install-termux.sh"])

    def test_dependency_authority_points_to_scriptures(self):
        status = self.engine.dependency_status(self.root / "missing" / "DEPENDENCIES.md")
        self.assertEqual(status["source"], "https://github.com/machackabook/scriptures/tree/main/dependencies")

if __name__ == "__main__":
    unittest.main()
