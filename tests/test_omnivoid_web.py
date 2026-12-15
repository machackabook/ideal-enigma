import io
import json
import pathlib
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
import zipfile
from http.server import ThreadingHTTPServer

from runtime.omnivoid import OmniVoid
from runtime.omnivoid_web import OmniVoidHandler

def zip_payload():
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("package.json", json.dumps({"scripts": {"test": "node test.js"}}))
        archive.writestr("test.js", "console.log('ok')")
    return buffer.getvalue()

class OmniVoidWebContracts(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.temp.name) / "store"
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), OmniVoidHandler)
        self.server.root = self.root
        self.server.token = "local-test-token"
        self.server.engine = OmniVoid(self.root)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.url = "http://127.0.0.1:" + str(self.server.server_port)
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=5)
        self.temp.cleanup()

    def request(self, path, data=None, headers=None):
        request = urllib.request.Request(self.url + path, data=data, headers=headers or {})
        try:
            with self.opener.open(request, timeout=5) as response:
                return response.status, response.read()
        except urllib.error.HTTPError as error:
            return error.code, error.read()

    def test_absorb_stream_endpoint_requires_token_and_stores_archive(self):
        payload = zip_payload()
        status, _ = self.request("/api/absorb", data=payload, headers={
            "Content-Type": "application/zip",
            "X-App-Name": "web-upload",
        })
        self.assertEqual(status, 401)
        status, body = self.request("/api/absorb", data=payload, headers={
            "Authorization": "Bearer local-test-token",
            "Content-Type": "application/zip",
            "X-App-Name": "web-upload",
        })
        self.assertEqual(status, 201)
        result = json.loads(body)
        self.assertEqual(result["name"], "web-upload")
        self.assertEqual(result["archive_bytes"], len(payload))

    def test_foreign_origin_is_rejected(self):
        status, _ = self.request("/api/apps", headers={
            "Authorization": "Bearer local-test-token",
            "Origin": "https://evil.example",
        })
        self.assertEqual(status, 403)

if __name__ == "__main__":
    unittest.main()
