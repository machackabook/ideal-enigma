#!/usr/bin/env python3
"""OmniVoid: bounded archive absorption, capability indexing, aliases and execution."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
import zipfile
from datetime import datetime, timezone
from typing import BinaryIO, Iterator

CHUNK_SIZE = 1024 * 1024
MAX_ARCHIVE_BYTES = 256 * 1024 * 1024
MAX_EXPANDED_BYTES = 2 * 1024 * 1024 * 1024
MAX_FILES = 20000
MAX_COMPRESSION_RATIO = 200
MAX_EXECUTION_SECONDS = 300
SCRIPTURES_REPO = "https://github.com/machackabook/scriptures"
SCRIPTURES_DEPENDENCIES = SCRIPTURES_REPO + "/tree/main/dependencies"
NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._ -]{0,79}$")
ALIAS_RE = re.compile(r"^[A-Za-z][A-Za-z0-9._-]{0,47}$")
LANGUAGES = {
    ".py": "Python", ".pyi": "Python", ".js": "JavaScript", ".mjs": "JavaScript",
    ".cjs": "JavaScript", ".jsx": "JavaScript/React", ".ts": "TypeScript",
    ".tsx": "TypeScript/React", ".rs": "Rust", ".go": "Go", ".java": "Java",
    ".kt": "Kotlin", ".kts": "Kotlin", ".swift": "Swift", ".c": "C",
    ".h": "C/C++ header", ".cc": "C++", ".cpp": "C++", ".hpp": "C++",
    ".cs": "C#", ".rb": "Ruby", ".php": "PHP", ".sh": "Shell",
    ".bash": "Shell", ".zsh": "Shell", ".ps1": "PowerShell", ".lua": "Lua",
    ".dart": "Dart", ".ex": "Elixir", ".exs": "Elixir", ".erl": "Erlang",
    ".hs": "Haskell", ".scala": "Scala", ".clj": "Clojure", ".r": "R",
    ".jl": "Julia", ".wasm": "WebAssembly", ".html": "HTML",
}
BINARY_SUFFIXES = {
    ".exe", ".dll", ".so", ".dylib", ".bin", ".wasm", ".a", ".lib",
    ".o", ".obj", ".class", ".jar", ".apk", ".dmg", ".msi",
}
NON_FUNCTIONAL_SUFFIXES = {
    ".css", ".scss", ".sass", ".less", ".map", ".lock", ".svg", ".png",
    ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".woff", ".woff2", ".ttf",
    ".otf", ".pdf", ".md", ".rst", ".txt", ".csv",
}
ALLOWED_RUNNERS = {"npm", "pnpm", "yarn", "python", "python3", "node", "cargo", "go", "make"}

class OmniVoidError(ValueError):
    """Expected, user-correctable OmniVoid operation failure."""

class ArchiveRejected(OmniVoidError):
    """Archive failed structural, path, or resource policy."""

class StreamReader:
    """Length-bounded, incremental reader for HTTP request bodies and file streams."""
    def __init__(self, source: BinaryIO, length: int, limit: int = MAX_ARCHIVE_BYTES):
        if length < 1 or length > limit:
            raise ArchiveRejected(f"Stream length must be between 1 and {limit} bytes")
        self.source = source
        self.remaining = length
        self.total = 0

    def read(self, n: int = -1) -> bytes:
        wanted = self.remaining if n is None or n < 0 else min(n, self.remaining)
        if wanted == 0:
            return b""
        data = self.source.read(wanted)
        if not data:
            raise ArchiveRejected("Input stream ended before Content-Length bytes arrived")
        self.remaining -= len(data)
        self.total += len(data)
        return data

    def readexactly(self, n: int) -> bytes:
        if n < 0 or n > self.remaining:
            raise ArchiveRejected("Requested byte count exceeds remaining stream")
        parts = []
        left = n
        while left:
            part = self.read(left)
            parts.append(part)
            left -= len(part)
        return b"".join(parts)

    def iter_chunked(self, n: int = CHUNK_SIZE) -> Iterator[bytes]:
        if n < 1:
            raise ValueError("Chunk size must be positive")
        while self.remaining:
            yield self.read(min(n, self.remaining))

    def iter_any(self) -> Iterator[bytes]:
        while self.remaining:
            yield self.read(min(CHUNK_SIZE, self.remaining))

def _canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")

def _sha256_file(path: pathlib.Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while True:
            block = stream.read(CHUNK_SIZE)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest()

def _atomic_write(path: pathlib.Path, data: bytes, mode: int = 0o600) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=".omni-", suffix=".tmp", dir=str(path.parent))
    temp = pathlib.Path(temp_name)
    try:
        with os.fdopen(fd, "wb") as output:
            output.write(data)
            output.flush()
            os.fsync(output.fileno())
        os.chmod(temp, mode)
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)

def _safe_member(name: str) -> pathlib.PurePosixPath:
    if not name or "\x00" in name or "\\" in name:
        raise ArchiveRejected(f"Unsafe archive member name: {name!r}")
    raw_parts = name.rstrip("/").split("/")
    if not raw_parts or any(part in ("", ".", "..") for part in raw_parts):
        raise ArchiveRejected(f"Archive path traversal rejected: {name!r}")
    path = pathlib.PurePosixPath(name)
    if path.is_absolute() or any(part in ("", ".", "..") for part in path.parts):
        raise ArchiveRejected(f"Archive path traversal rejected: {name!r}")
    if path.parts and re.match(r"^[A-Za-z]:", path.parts[0]):
        raise ArchiveRejected(f"Drive-qualified archive path rejected: {name!r}")
    return path

def _archive_inventory(zf: zipfile.ZipFile) -> list[tuple[zipfile.ZipInfo, pathlib.PurePosixPath]]:
    infos = zf.infolist()
    if len(infos) > MAX_FILES:
        raise ArchiveRejected(f"Archive contains more than {MAX_FILES} entries")
    total = 0
    seen = set()
    accepted = []
    for info in infos:
        mode = (info.external_attr >> 16) & 0xFFFF
        file_type = stat.S_IFMT(mode)
        if stat.S_ISLNK(mode) or file_type not in (0, stat.S_IFREG, stat.S_IFDIR):
            raise ArchiveRejected(f"Non-regular archive entry rejected: {info.filename}")
        path = _safe_member(info.filename)
        if info.is_dir():
            continue
        key = path.as_posix().casefold()
        if key in seen:
            raise ArchiveRejected(f"Duplicate archive path: {info.filename}")
        seen.add(key)
        if info.flag_bits & 0x1:
            raise ArchiveRejected(f"Encrypted ZIP member is unsupported: {info.filename}")
        if info.file_size < 0 or info.compress_size < 0:
            raise ArchiveRejected("Negative ZIP member size")
        total += info.file_size
        if total > MAX_EXPANDED_BYTES:
            raise ArchiveRejected("Archive expanded size exceeds configured limit")
        if info.file_size and info.compress_size == 0:
            raise ArchiveRejected(f"Invalid compressed size: {info.filename}")
        if info.compress_size and info.file_size / info.compress_size > MAX_COMPRESSION_RATIO:
            raise ArchiveRejected(f"Compression ratio exceeds limit: {info.filename}")
        accepted.append((info, path))
    return accepted

class OmniVoid:
    """Persistent application store. Ingestion never executes imported code."""
    def __init__(self, root: str | pathlib.Path):
        self.root = pathlib.Path(root).expanduser().resolve()
        self.apps_dir = self.root / "apps"
        self.objects_dir = self.root / "objects" / "sha256"
        self.incoming_dir = self.root / "incoming"
        self.state_dir = self.root / "state"
        self.registry_path = self.state_dir / "registry.json"
        self.aliases_path = self.state_dir / "aliases.json"
        self.trust_path = self.state_dir / "trust.json"
        self.ledger_path = self.state_dir / "events.jsonl"
        for directory in (self.apps_dir, self.objects_dir, self.incoming_dir, self.state_dir):
            directory.mkdir(parents=True, exist_ok=True)
            directory.chmod(0o700)
        self.lock = threading.RLock()
        self.registry = self._read_json(self.registry_path, {"apps": {}})
        self.aliases = self._read_json(self.aliases_path, {"aliases": {}})
        self.trust = self._read_json(self.trust_path, {"trusted": {}})

    @staticmethod
    def _read_json(path: pathlib.Path, default: dict) -> dict:
        if not path.exists():
            return default
        value = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(value, dict):
            raise OmniVoidError(f"Invalid registry document: {path.name}")
        return value

    def _save_registry(self) -> None:
        _atomic_write(self.registry_path, _canonical(self.registry) + b"\n")

    def _save_aliases(self) -> None:
        _atomic_write(self.aliases_path, _canonical(self.aliases) + b"\n")

    def _save_trust(self) -> None:
        _atomic_write(self.trust_path, _canonical(self.trust) + b"\n")

    def _event(self, kind: str, detail: dict) -> dict:
        previous = "0" * 64
        if self.ledger_path.exists():
            rows = self.ledger_path.read_bytes().splitlines()
            if rows:
                last = json.loads(rows[-1])
                previous = last["hash"]
        row = {"time": datetime.now(timezone.utc).isoformat(), "kind": kind,
               "detail": detail, "previous": previous}
        row["hash"] = hashlib.sha256(_canonical(row)).hexdigest()
        with self.ledger_path.open("ab") as ledger:
            ledger.write(_canonical(row) + b"\n")
            ledger.flush()
            os.fsync(ledger.fileno())
        return row

    def _store_object(self, source: BinaryIO, expected_size: int) -> tuple[str, int]:
        fd, temp_name = tempfile.mkstemp(prefix="object-", dir=str(self.incoming_dir))
        temp = pathlib.Path(temp_name)
        digest = hashlib.sha256()
        total = 0
        try:
            with os.fdopen(fd, "wb") as output:
                while True:
                    block = source.read(CHUNK_SIZE)
                    if not block:
                        break
                    total += len(block)
                    if total > expected_size:
                        raise ArchiveRejected("ZIP member expanded beyond its declared size")
                    digest.update(block)
                    output.write(block)
                output.flush()
                os.fsync(output.fileno())
            if total != expected_size:
                raise ArchiveRejected("ZIP member size did not match its directory record")
            hexdigest = digest.hexdigest()
            target = self.objects_dir / hexdigest[:2] / hexdigest
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.exists():
                if _sha256_file(target) != hexdigest:
                    raise OmniVoidError(f"Content-addressed object is corrupt: {hexdigest}")
                temp.unlink()
            else:
                os.chmod(temp, 0o400)
                os.replace(temp, target)
            return hexdigest, total
        finally:
            temp.unlink(missing_ok=True)

    def absorb_stream(self, source: BinaryIO, length: int, app_name: str) -> dict:
        if not isinstance(app_name, str) or not NAME_RE.fullmatch(app_name.strip()):
            raise OmniVoidError("App name must be 1–80 safe letters, digits, spaces, dots, underscores or hyphens")
        app_name = app_name.strip()
        stream = source if isinstance(source, StreamReader) else StreamReader(source, length)
        fd, temp_name = tempfile.mkstemp(prefix="upload-", suffix=".zip", dir=str(self.incoming_dir))
        archive_temp = pathlib.Path(temp_name)
        archive_hash = hashlib.sha256()
        total = 0
        try:
            with os.fdopen(fd, "wb") as output:
                for block in stream.iter_chunked():
                    total += len(block)
                    archive_hash.update(block)
                    output.write(block)
                output.flush()
                os.fsync(output.fileno())
            archive_digest = archive_hash.hexdigest()
            with zipfile.ZipFile(archive_temp, "r") as archive:
                inventory = _archive_inventory(archive)
                app_id = re.sub(r"[^A-Za-z0-9._-]+", "-", app_name).strip("-.").lower()
                if not app_id:
                    raise OmniVoidError("App name produced an empty identifier")
                if app_id in self.registry["apps"]:
                    app_id = f"{app_id}-{archive_digest[:8]}"
                app_root = self.apps_dir / app_id
                if app_root.exists():
                    raise OmniVoidError(f"Application folder already exists: {app_id}")
                staging = self.incoming_dir / ("stage-" + app_id + "-" + str(time.time_ns()))
                files = []
                languages = {}
                capabilities = {}
                total_written = 0
                staging.mkdir(mode=0o700)
                try:
                    for info, relative in inventory:
                        with archive.open(info, "r") as member:
                            object_hash, byte_count = self._store_object(member, info.file_size)
                        total_written += byte_count
                        object_path = self.objects_dir / object_hash[:2] / object_hash
                        target = staging / "files" / pathlib.Path(*relative.parts)
                        target.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copyfile(object_path, target)
                        os.chmod(target, 0o400)
                        suffix = pathlib.Path(relative.name).suffix.lower()
                        language = LANGUAGES.get(suffix)
                        if language:
                            languages[language] = languages.get(language, 0) + 1
                        kind = "source" if language else "binary" if suffix in BINARY_SUFFIXES else "asset" if suffix in NON_FUNCTIONAL_SUFFIXES else "other"
                        functional = kind == "source"
                        files.append({"path": relative.as_posix(), "sha256": object_hash,
                                      "bytes": byte_count, "language": language, "kind": kind,
                                      "functional_index": functional})
                    archive_object = self.objects_dir / archive_digest[:2] / archive_digest
                    archive_object.parent.mkdir(parents=True, exist_ok=True)
                    if archive_object.exists():
                        if _sha256_file(archive_object) != archive_digest:
                            raise OmniVoidError("Archive object hash collision or corruption")
                    else:
                        shutil.copyfile(archive_temp, archive_object)
                        os.chmod(archive_object, 0o400)
                    capabilities = self._discover_capabilities(staging / "files", files)
                    manifest = {
                        "schema": "omnivoid.app.v1", "app_id": app_id, "name": app_name,
                        "archive_sha256": archive_digest, "archive_bytes": total,
                        "expanded_bytes": total_written, "absorbed_at": datetime.now(timezone.utc).isoformat(),
                        "languages": languages, "files": files, "capabilities": capabilities,
                        "execution": "disabled-until-explicit-trust",
                    }
                    _atomic_write(staging / "app.json", _canonical(manifest) + b"\n")
                    os.replace(staging, app_root)
                    self.registry["apps"][app_id] = {
                        "name": app_name, "archive_sha256": archive_digest,
                        "archive_bytes": total, "expanded_bytes": total_written,
                        "file_count": len(files), "languages": languages,
                        "capabilities": sorted(capabilities), "path": str(app_root),
                    }
                    self._save_registry()
                    self._event("absorb", {"app_id": app_id, "archive_sha256": archive_digest,
                                           "files": len(files), "expanded_bytes": total_written})
                    return manifest
                finally:
                    if staging.exists():
                        shutil.rmtree(staging)
        except zipfile.BadZipFile as error:
            raise ArchiveRejected("Invalid ZIP archive or CRC failure") from error
        finally:
            archive_temp.unlink(missing_ok=True)

    def absorb_file(self, path: str | pathlib.Path, app_name: str | None = None) -> dict:
        archive = pathlib.Path(path).expanduser().resolve()
        if not archive.is_file() or archive.is_symlink():
            raise OmniVoidError("Input must be a regular ZIP file")
        size = archive.stat().st_size
        if size > MAX_ARCHIVE_BYTES:
            raise ArchiveRejected("Archive exceeds 256 MiB upload limit")
        with archive.open("rb") as source:
            return self.absorb_stream(source, size, app_name or archive.stem)

    def _discover_capabilities(self, root: pathlib.Path, files: list[dict]) -> dict:
        capabilities = {}
        manifest_names = ("package.json", "Makefile", "Cargo.toml", "go.mod", "pyproject.toml")
        project_root = root
        if not any((root / name).is_file() for name in manifest_names):
            candidates = [item for item in root.iterdir() if item.is_dir() and not item.is_symlink()
                          and any((item / name).is_file() for name in manifest_names)]
            if len(candidates) == 1:
                project_root = candidates[0]
        working_path = "." if project_root == root else project_root.relative_to(root).as_posix()
        package_file = project_root / "package.json"
        if package_file.is_file():
            package = json.loads(package_file.read_text(encoding="utf-8"))
            scripts = package.get("scripts", {})
            if isinstance(scripts, dict):
                for name, command in scripts.items():
                    if isinstance(name, str) and isinstance(command, str):
                        capabilities["npm:" + name] = {
                            "runner": "npm", "argv": ["npm", "run", name],
                            "description": command[:240], "source": "package.json",
                        }
            bins = package.get("bin")
            if isinstance(bins, str):
                capabilities["node:bin"] = {"runner": "node", "argv": ["node", bins],
                                             "description": "Declared package executable", "source": "package.json"}
            elif isinstance(bins, dict):
                for name, entry in bins.items():
                    if isinstance(name, str) and isinstance(entry, str):
                        capabilities["node:" + name] = {"runner": "node", "argv": ["node", entry],
                                                         "description": "Declared package executable", "source": "package.json"}
        makefile = project_root / "Makefile"
        if makefile.is_file():
            for line in makefile.read_text(encoding="utf-8", errors="replace").splitlines():
                match = re.match(r"^([A-Za-z0-9_.-]+):(?:\s|$)", line)
                if match and match.group(1) not in (".PHONY",):
                    target = match.group(1)
                    capabilities["make:" + target] = {
                        "runner": "make", "argv": ["make", target],
                        "description": "Declared Make target", "source": "Makefile",
                    }
        cargo = project_root / "Cargo.toml"
        if cargo.is_file() and (project_root / "src/main.rs").is_file():
            capabilities["cargo:run"] = {"runner": "cargo", "argv": ["cargo", "run"],
                                         "description": "Rust application entry point", "source": "Cargo.toml"}
        go_mod = project_root / "go.mod"
        if go_mod.is_file() and any(item["path"].endswith(".go") for item in files):
            capabilities["go:run"] = {"runner": "go", "argv": ["go", "run", "."],
                                      "description": "Go module entry point", "source": "go.mod"}
        pyproject = project_root / "pyproject.toml"
        if pyproject.is_file():
            text = pyproject.read_text(encoding="utf-8", errors="replace")
            in_scripts = False
            for line in text.splitlines():
                if line.strip().startswith("["):
                    in_scripts = line.strip() == "[project.scripts]"
                    continue
                if in_scripts:
                    match = re.match(r"^\s*([A-Za-z0-9_.-]+)\s*=\s*[\"']([^\"']+)[\"']", line)
                    if match:
                        name, target = match.groups()
                        module = target.split(":", 1)[0]
                        capabilities["python:" + name] = {
                            "runner": "python", "argv": ["python3", "-m", module],
                            "description": "Declared Python project script", "source": "pyproject.toml",
                        }
        for capability in capabilities.values():
            capability["cwd"] = working_path
        return capabilities

    def list_apps(self) -> list[dict]:
        return [{"app_id": key, **value} for key, value in sorted(self.registry["apps"].items())]

    def inspect_app(self, app_id: str) -> dict:
        row = self.registry["apps"].get(app_id)
        if row is None:
            raise OmniVoidError(f"Unknown app: {app_id}")
        app_root = pathlib.Path(row["path"])
        if app_root.is_symlink() or not app_root.is_dir():
            raise OmniVoidError(f"Application folder missing or unsafe: {app_id}")
        manifest_path = app_root / "app.json"
        if not manifest_path.is_file() or manifest_path.is_symlink():
            raise OmniVoidError(f"Application manifest missing or unsafe: {app_id}")
        return json.loads(manifest_path.read_text(encoding="utf-8"))

    def verify_app(self, app_id: str) -> dict:
        manifest = self.inspect_app(app_id)
        app_root = pathlib.Path(self.registry["apps"][app_id]["path"])
        files_root = app_root / "files"
        if files_root.is_symlink() or not files_root.is_dir():
            raise OmniVoidError(f"Application file tree missing or unsafe: {app_id}")
        failures = []
        checked = 0
        for item in manifest["files"]:
            relative = _safe_member(item["path"])
            expected = item["sha256"]
            object_path = self.objects_dir / expected[:2] / expected
            tree_path = files_root / pathlib.Path(*relative.parts)
            object_ok = not object_path.is_symlink() and object_path.is_file() and _sha256_file(object_path) == expected
            tree_ok = not tree_path.is_symlink() and tree_path.is_file() and _sha256_file(tree_path) == expected
            if not object_ok:
                failures.append("object:" + item["path"])
            if not tree_ok:
                failures.append("tree:" + item["path"])
            if object_ok and tree_ok:
                checked += 1
        archive_path = self.objects_dir / manifest["archive_sha256"][:2] / manifest["archive_sha256"]
        archive_ok = archive_path.is_file() and not archive_path.is_symlink() and _sha256_file(archive_path) == manifest["archive_sha256"]
        if not archive_ok:
            failures.append("original-archive")
        result = {"app_id": app_id, "checked_objects": checked, "archive_verified": archive_ok,
                  "failures": failures, "verified": not failures}
        self._event("verify", result)
        return result

    def add_alias(self, alias: str, app_id: str, capability: str) -> dict:
        if not ALIAS_RE.fullmatch(alias):
            raise OmniVoidError("Alias must start with a letter and contain only letters, digits, dot, underscore or hyphen")
        manifest = self.inspect_app(app_id)
        target = manifest["capabilities"].get(capability)
        if target is None:
            raise OmniVoidError(f"Capability {capability!r} is not declared by {app_id}")
        self.aliases["aliases"][alias] = {"app_id": app_id, "capability": capability}
        self._save_aliases()
        self._event("alias-add", {"alias": alias, "app_id": app_id, "capability": capability})
        return {"alias": alias, "app_id": app_id, "capability": capability, "execution": "trust-required"}

    def trust_app(self, app_id: str, expected_sha256: str) -> dict:
        manifest = self.inspect_app(app_id)
        if not re.fullmatch(r"[a-f0-9]{64}", expected_sha256 or ""):
            raise OmniVoidError("Supply the exact 64-character archive SHA-256")
        if manifest["archive_sha256"] != expected_sha256:
            raise OmniVoidError("Trust digest does not match the absorbed archive")
        verification = self.verify_app(app_id)
        if not verification["verified"]:
            raise OmniVoidError("Application object verification failed; trust was not recorded")
        self.trust["trusted"][app_id] = expected_sha256
        self._save_trust()
        self._event("trust", {"app_id": app_id, "archive_sha256": expected_sha256})
        return {"app_id": app_id, "trusted_sha256": expected_sha256}

    def call_alias(self, alias: str, args: list[str] | None = None, timeout: int = 60) -> dict:
        binding = self.aliases["aliases"].get(alias)
        if binding is None:
            raise OmniVoidError(f"Unknown alias: {alias}")
        app_id = binding["app_id"]
        manifest = self.inspect_app(app_id)
        if self.trust["trusted"].get(app_id) != manifest["archive_sha256"]:
            raise OmniVoidError(f"{app_id} is not trusted. Review it, then run: omni trust {app_id} --sha256 {manifest['archive_sha256']}")
        if not self.verify_app(app_id)["verified"]:
            raise OmniVoidError(f"Application integrity verification failed: {app_id}")
        capability = manifest["capabilities"][binding["capability"]]
        argv = capability["argv"]
        if not argv or argv[0] not in ALLOWED_RUNNERS:
            raise OmniVoidError(f"Runner is not in the execution allowlist: {argv[0] if argv else 'empty'}")
        if timeout < 1 or timeout > MAX_EXECUTION_SECONDS:
            raise OmniVoidError(f"Timeout must be between 1 and {MAX_EXECUTION_SECONDS} seconds")
        app_root = pathlib.Path(self.registry["apps"][app_id]["path"]) / "files"
        relative_cwd = pathlib.PurePosixPath(capability.get("cwd", "."))
        if relative_cwd.is_absolute() or ".." in relative_cwd.parts or app_root.is_symlink():
            raise OmniVoidError("Capability working directory is unsafe")
        working_dir = app_root
        for part in relative_cwd.parts:
            working_dir = working_dir / part
            if working_dir.is_symlink():
                raise OmniVoidError("Capability working directory contains a symlink")
        working_dir = working_dir.resolve()
        if not working_dir.is_dir() or os.path.commonpath((str(app_root.resolve()), str(working_dir))) != str(app_root.resolve()):
            raise OmniVoidError("Capability working directory escapes the absorbed application")
        command = argv + list(args or [])
        environment = {"PATH": os.environ.get("PATH", ""), "HOME": str(app_root),
                       "TMPDIR": os.environ.get("TMPDIR", str(self.incoming_dir)),
                       "LANG": os.environ.get("LANG", "C.UTF-8"), "CI": "1"}
        try:
            result = subprocess.run(command, cwd=working_dir, env=environment, shell=False,
                                    capture_output=True, text=True, timeout=timeout, check=False)
        except subprocess.TimeoutExpired as error:
            self._event("call-timeout", {"alias": alias, "app_id": app_id, "timeout": timeout})
            raise OmniVoidError(f"Capability exceeded {timeout} second timeout") from error
        except OSError as error:
            raise OmniVoidError(f"Could not start runner {argv[0]}: {error}") from error
        receipt = {"alias": alias, "app_id": app_id, "capability": binding["capability"],
                   "returncode": result.returncode, "stdout": result.stdout[-12000:],
                   "stderr": result.stderr[-12000:], "timeout_seconds": timeout}
        self._event("call", {key: value for key, value in receipt.items() if key not in ("stdout", "stderr")})
        return receipt

    def unzip_all(self, directory: str | pathlib.Path) -> list[dict]:
        root = pathlib.Path(directory).expanduser().resolve()
        if not root.is_dir() or root.is_symlink():
            raise OmniVoidError(f"Downloads directory does not exist: {root}")
        results = []
        for archive_path in sorted(root.glob("*.zip")):
            if archive_path.is_symlink() or not archive_path.is_file():
                continue
            destination = root / archive_path.stem
            if destination.exists():
                results.append({"archive": archive_path.name, "status": "skipped-existing", "destination": str(destination)})
                continue
            stage = pathlib.Path(tempfile.mkdtemp(prefix=".omni-unzip-", dir=str(root)))
            try:
                with zipfile.ZipFile(archive_path, "r") as archive:
                    inventory = _archive_inventory(archive)
                    for info, relative in inventory:
                        target = stage / pathlib.Path(*relative.parts)
                        target.parent.mkdir(parents=True, exist_ok=True)
                        with archive.open(info, "r") as source, target.open("xb") as output:
                            shutil.copyfileobj(source, output, CHUNK_SIZE)
                os.replace(stage, destination)
                results.append({"archive": archive_path.name, "status": "extracted", "destination": str(destination)})
            except zipfile.BadZipFile:
                results.append({"archive": archive_path.name, "status": "rejected", "reason": "invalid ZIP or CRC failure"})
            except ArchiveRejected as error:
                results.append({"archive": archive_path.name, "status": "rejected", "reason": str(error)[:500]})
            except OSError as error:
                results.append({"archive": archive_path.name, "status": "error", "reason": str(error)[:500]})
            finally:
                if stage.exists():
                    shutil.rmtree(stage)
        self._event("unzip-all", {"directory": str(root), "results": len(results)})
        return results

    def update_repositories(self, directory: str | pathlib.Path, max_depth: int = 4) -> list[dict]:
        root = pathlib.Path(directory).expanduser().resolve()
        if not root.is_dir() or root.is_symlink():
            raise OmniVoidError(f"Repository root does not exist: {root}")
        git = shutil.which("git")
        if not git:
            raise OmniVoidError("Git is not installed or not on PATH")
        repositories = []
        for folder, dirs, files in os.walk(root, followlinks=False):
            current = pathlib.Path(folder)
            depth = len(current.relative_to(root).parts)
            dirs[:] = sorted(d for d in dirs if d != ".git" and not (current / d).is_symlink())
            if depth >= max_depth:
                dirs[:] = []
            if (current / ".git").exists() or (current / ".git").is_file():
                repositories.append(current)
                dirs[:] = []
        results = []
        for repository in repositories:
            status = subprocess.run([git, "-C", str(repository), "status", "--porcelain"],
                                    capture_output=True, text=True, timeout=20, check=False)
            if status.returncode != 0:
                results.append({"repository": str(repository), "status": "error", "reason": status.stderr.strip()[:500]})
                continue
            if status.stdout.strip():
                results.append({"repository": str(repository), "status": "skipped-dirty"})
                continue
            upstream = subprocess.run([git, "-C", str(repository), "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}"],
                                      capture_output=True, text=True, timeout=20, check=False)
            if upstream.returncode != 0:
                results.append({"repository": str(repository), "status": "skipped-no-upstream"})
                continue
            pull = subprocess.run([git, "-C", str(repository), "pull", "--ff-only"],
                                  capture_output=True, text=True, timeout=120, check=False)
            results.append({"repository": str(repository),
                            "status": "updated" if pull.returncode == 0 else "error",
                            "output": (pull.stdout + pull.stderr).strip()[-2000:]})
        self._event("repo-update", {"root": str(root), "repositories": len(results)})
        return results

    def dependency_status(self, path: str | pathlib.Path | None = None) -> dict:
        configured = path or os.environ.get("OMNI_SCRIPTURES_DEPS_DIR")
        candidates = [pathlib.Path(configured).expanduser()] if configured else [
            pathlib.Path.home() / "src/scriptures/dependencies",
            pathlib.Path.home() / "scriptures/dependencies",
            pathlib.Path.home() / "NEXUS/scriptures/dependencies",
        ]
        for candidate in candidates:
            if candidate.is_file() and not candidate.is_symlink():
                candidate = candidate.parent
            if candidate.is_dir() and not candidate.is_symlink():
                entries = sorted(item.name for item in candidate.iterdir()
                                 if item.is_file() and not item.is_symlink())
                return {"source": str(candidate.resolve()), "available": True,
                        "entries": entries, "authority": SCRIPTURES_REPO}
        return {"source": SCRIPTURES_DEPENDENCIES, "available": False,
                "instruction": "Clone the private Scriptures repository or set OMNI_SCRIPTURES_DEPS_DIR to its dependencies directory."}

def _install_homebrew() -> int:
    if sys.platform != "darwin":
        raise OmniVoidError("Homebrew installation is supported only on macOS")
    brew = shutil.which("brew")
    if brew:
        result = subprocess.run([brew, "--version"], capture_output=True, text=True, check=False)
        print(result.stdout.strip() or result.stderr.strip())
        return result.returncode
    answer = input("Install Homebrew using the official upstream installer? [y/N] ").strip().lower()
    if answer != "y":
        print("Homebrew installation not approved; no changes made.")
        return 2
    url = "https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh"
    fd, name = tempfile.mkstemp(prefix="homebrew-install-", suffix=".sh")
    installer = pathlib.Path(name)
    try:
        with os.fdopen(fd, "wb") as output, urllib.request.urlopen(url, timeout=30) as response:
            while True:
                block = response.read(CHUNK_SIZE)
                if not block:
                    break
                output.write(block)
            output.flush()
            os.fsync(output.fileno())
        print(f"Running official installer downloaded from {url}")
        result = subprocess.run(["/bin/bash", str(installer)], check=False)
        return result.returncode
    finally:
        installer.unlink(missing_ok=True)

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="omni", description="OmniVoid application and capability command hub")
    parser.add_argument("--root", default=os.environ.get("OMNIVOID_HOME", str(pathlib.Path.home() / "Æ/omnivoid")))
    sub = parser.add_subparsers(dest="command", required=True)
    absorb = sub.add_parser("absorb", help="Absorb and index a ZIP application")
    absorb.add_argument("archive")
    absorb.add_argument("--name")
    sub.add_parser("list", help="List absorbed applications")
    inspect = sub.add_parser("inspect", help="Inspect one absorbed application")
    inspect.add_argument("app_id")
    verify = sub.add_parser("verify", help="Verify all content-addressed objects for an app")
    verify.add_argument("app_id")
    alias = sub.add_parser("alias", help="Manage a command alias")
    alias_sub = alias.add_subparsers(dest="alias_action", required=True)
    add = alias_sub.add_parser("add")
    add.add_argument("alias")
    add.add_argument("app_id")
    add.add_argument("capability")
    trust = sub.add_parser("trust", help="Explicitly trust an absorbed archive by its exact digest")
    trust.add_argument("app_id")
    trust.add_argument("--sha256", required=True)
    call = sub.add_parser("call", help="Invoke an explicitly trusted capability alias")
    call.add_argument("alias")
    call.add_argument("args", nargs=argparse.REMAINDER)
    call.add_argument("--timeout", type=int, default=60)
    unzip = sub.add_parser("unzip", help="Safely extract ZIP archives")
    unzip.add_argument("scope", choices=["all"])
    unzip.add_argument("directory", nargs="?", default=str(pathlib.Path.home() / "Downloads"))
    update = sub.add_parser("update", help="Update clean Git repositories")
    update.add_argument("scope", nargs="+", choices=["all", "repos"])
    update.add_argument("--repos-root", default=os.environ.get("OMNI_REPOS_ROOT", str(pathlib.Path.home() / "src")))
    install = sub.add_parser("install", help="Install supported host tools")
    install.add_argument("package", choices=["homebrew"])
    deps = sub.add_parser("deps", help="Inspect dependency authority")
    deps.add_argument("action", choices=["show"], default="show", nargs="?")
    args = parser.parse_args(argv)
    if args.command == "install":
        return _install_homebrew()
    engine = OmniVoid(args.root)
    if args.command == "absorb":
        result = engine.absorb_file(args.archive, args.name)
    elif args.command == "list":
        result = engine.list_apps()
    elif args.command == "inspect":
        result = engine.inspect_app(args.app_id)
    elif args.command == "verify":
        result = engine.verify_app(args.app_id)
    elif args.command == "alias":
        result = engine.add_alias(args.alias, args.app_id, args.capability)
    elif args.command == "trust":
        result = engine.trust_app(args.app_id, args.sha256)
    elif args.command == "call":
        result = engine.call_alias(args.alias, args.args, args.timeout)
    elif args.command == "unzip":
        result = engine.unzip_all(args.directory)
    elif args.command == "update":
        if args.scope != ["all", "repos"]:
            raise OmniVoidError("Use: omni update all repos [--repos-root PATH]")
        result = engine.update_repositories(args.repos_root)
    elif args.command == "deps":
        result = engine.dependency_status()
    else:
        raise OmniVoidError(f"Unsupported command: {args.command}")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
