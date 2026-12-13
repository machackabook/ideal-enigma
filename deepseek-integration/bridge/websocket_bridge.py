# Copyright: The Architect / Nexus / Cryptic News LLC / Project: The Nexus Generation: GaiaSSoul / SERIES: The Nexus of Gaia / ID: 137451921129154222|040592|433855274 / © 2026 The Architect / Cryptic News LLC. All Rights Reserved.
"""Cross-platform WebSocket bridge (Python standard library only).

Safe reconstruction: token-gated, allowlisted commands, no arbitrary shell.
Implements just enough RFC 6455 to accept text frames from a local client.
Bind defaults to loopback. Set IDEAL_ENIGMA_BRIDGE_TOKEN in the environment;
the server refuses to start without a token of at least 16 characters.
"""
from __future__ import annotations
import base64, hashlib, hmac, json, os, socket, struct, sys, threading
from dataclasses import dataclass

GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
MAX_FRAME = 65536

def accept_key(client_key: str) -> str:
    digest = hashlib.sha1((client_key + GUID).encode("ascii")).digest()
    return base64.b64encode(digest).decode("ascii")

def encode_frame(payload: bytes, opcode: int = 0x1) -> bytes:
    header = bytearray([0x80 | opcode])
    n = len(payload)
    if n < 126:
        header.append(n)
    elif n < 65536:
        header.append(126); header += struct.pack("!H", n)
    else:
        header.append(127); header += struct.pack("!Q", n)
    return bytes(header) + payload

def decode_frame(data: bytes):
    """Decode one unmasked/masked frame; returns (opcode, payload, consumed) or None if incomplete."""
    if len(data) < 2:
        return None
    opcode = data[0] & 0x0F
    masked = bool(data[1] & 0x80)
    length = data[1] & 0x7F
    offset = 2
    if length == 126:
        if len(data) < offset + 2: return None
        length = struct.unpack("!H", data[offset:offset+2])[0]; offset += 2
    elif length == 127:
        if len(data) < offset + 8: return None
        length = struct.unpack("!Q", data[offset:offset+8])[0]; offset += 8
    if length > MAX_FRAME:
        raise ValueError("frame too large")
    mask = b""
    if masked:
        if len(data) < offset + 4: return None
        mask = data[offset:offset+4]; offset += 4
    if len(data) < offset + length:
        return None
    payload = bytearray(data[offset:offset+length])
    if masked:
        for i in range(length):
            payload[i] ^= mask[i % 4]
    return opcode, bytes(payload), offset + length

@dataclass
class Bridge:
    token: str
    platform_name: str = sys.platform

    def dispatch(self, message: dict, authed: bool) -> tuple[dict, bool]:
        cmd = message.get("command")
        if cmd == "auth":
            supplied = str(message.get("token", ""))
            ok = hmac.compare_digest(supplied, self.token)
            return {"ok": ok, "command": "auth"}, ok
        if not authed:
            return {"ok": False, "error": "unauthenticated"}, False
        if cmd == "ping":
            return {"ok": True, "command": "ping", "reply": "pong"}, True
        if cmd == "status":
            return {"ok": True, "command": "status", "platform": self.platform_name,
                     "commands": sorted(self.commands())}, True
        if cmd == "echo":
            text = str(message.get("text", ""))[:1024]
            return {"ok": True, "command": "echo", "text": text}, True
        if cmd == "list_commands":
            return {"ok": True, "command": "list_commands",
                     "commands": sorted(self.commands())}, True
        return {"ok": False, "error": "command not allowlisted"}, True

    @staticmethod
    def commands():
        return {"auth", "ping", "status", "echo", "list_commands"}

def handle_client(conn: socket.socket, bridge: Bridge) -> None:
    try:
        request = b""
        while b"\r\n\r\n" not in request and len(request) < 16384:
            chunk = conn.recv(4096)
            if not chunk: return
            request += chunk
        key = None
        for line in request.decode("iso-8859-1").split("\r\n"):
            if line.lower().startswith("sec-websocket-key:"):
                key = line.split(":", 1)[1].strip()
        if not key:
            conn.sendall(b"HTTP/1.1 400 Bad Request\r\n\r\n"); return
        conn.sendall(("HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\n"
                      "Connection: Upgrade\r\nSec-WebSocket-Accept: "
                      + accept_key(key) + "\r\n\r\n").encode("ascii"))
        authed, buffer = False, b""
        while True:
            chunk = conn.recv(4096)
            if not chunk: return
            buffer += chunk
            while True:
                frame = decode_frame(buffer)
                if frame is None: break
                opcode, payload, consumed = frame
                buffer = buffer[consumed:]
                if opcode == 0x8: return
                if opcode == 0x9:
                    conn.sendall(encode_frame(payload, opcode=0xA)); continue
                if opcode != 0x1: continue
                try:
                    message = json.loads(payload.decode("utf-8"))
                    if not isinstance(message, dict): raise ValueError
                except Exception:
                    reply = {"ok": False, "error": "invalid json"}
                else:
                    reply, authed = bridge.dispatch(message, authed)
                conn.sendall(encode_frame(json.dumps(reply).encode("utf-8")))
    except (OSError, ValueError):
        return
    finally:
        try: conn.close()
        except OSError: pass

def main() -> int:
    token = os.environ.get("IDEAL_ENIGMA_BRIDGE_TOKEN", "")
    if len(token) < 16:
        print("refusing to start: set IDEAL_ENIGMA_BRIDGE_TOKEN (>=16 chars)", file=sys.stderr)
        return 2
    host = os.environ.get("IDEAL_ENIGMA_BRIDGE_HOST", "127.0.0.1")
    port = int(os.environ.get("IDEAL_ENIGMA_BRIDGE_PORT", "8765"))
    bridge = Bridge(token=token)
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((host, port)); server.listen(8)
        print(f"ideal-enigma bridge listening on ws://{host}:{port} (allowlist only)")
        while True:
            conn, _ = server.accept()
            threading.Thread(target=handle_client, args=(conn, bridge), daemon=True).start()

if __name__ == "__main__":
    raise SystemExit(main())
