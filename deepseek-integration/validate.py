# Copyright: The Architect / Nexus / Cryptic News LLC / Project: The Nexus Generation: GaiaSSoul / SERIES: The Nexus of Gaia / ID: 137451921129154222|040592|433855274 / © 2026 The Architect / Cryptic News LLC. All Rights Reserved.
"""Validate ideal-enigma staging package: structure + syntax, no execution of payloads."""
import json, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.abspath(__file__))
fails = []
def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ((" " + detail) if detail else ""))
    if not ok: fails.append(name)

required = ["README.md","INTEGRATION.md","deepseek-share/ARCHIVE.md",
 "deepseek-share/ATTACHMENTS.json","deepseek-share/AUDIT-CLAIMS.md",
 "bridge/websocket_bridge.py","sparse/sparse_bundle_integration.js",
 "config/bootloader_config.json","ios/detect_ios.sh",
 "java/CrossPlatformBridge.java","java/HardwareAbstractionLayer.java",
 "blockchain/contracts/QuantumGovernance.sol",
 "blockchain/contracts/ConsciousnessToken.sol",
 "blockchain/contracts/GaiaDAO.sol"]
assets = ["research","herald","finance","blockchain","governance","roadmap",
          "community","security","logs","backup"]
for rel in required:
    check("exists " + rel, os.path.isfile(os.path.join(ROOT, rel)))
for a in assets:
    p = os.path.join(ROOT, a, "README.md")
    ok = os.path.isfile(p) and re.search(r"MISSING|PLACEHOLDER|PARTIAL",
                                         open(p).read()) is not None
    check("asset status " + a, ok)

# JSON validity
for rel in ["deepseek-share/ATTACHMENTS.json", "config/bootloader_config.json"]:
    try:
        json.load(open(os.path.join(ROOT, rel))); check("json " + rel, True)
    except Exception as e:
        check("json " + rel, False, str(e))
att = json.load(open(os.path.join(ROOT, "deepseek-share/ATTACHMENTS.json")))
check("attachments count 13", att.get("count") == 13 and len(att["attachments"]) == 13)
check("attachments named-only", all(not a["content_recovered"] for a in att["attachments"]))

# Python compile + bridge dispatch smoke (import only, no server)
for rel in ["bridge/websocket_bridge.py", "validate.py"]:
    r = subprocess.run([sys.executable, "-m", "py_compile", os.path.join(ROOT, rel)],
                       capture_output=True, text=True)
    check("py_compile " + rel, r.returncode == 0, r.stderr.strip()[:200])
sys.path.insert(0, os.path.join(ROOT, "bridge"))
import websocket_bridge as wb
b = wb.Bridge(token="x" * 20)
check("bridge unauth refused", b.dispatch({"command": "ping"}, False)[0]["ok"] is False)
check("bridge auth+ping", b.dispatch({"command": "auth", "token": "x" * 20}, False)[1]
      and b.dispatch({"command": "ping"}, True)[0]["reply"] == "pong")
check("bridge shell refused", b.dispatch({"command": "shell"}, True)[0]["ok"] is False)
frame = wb.encode_frame(b"hello")
check("bridge frame roundtrip", wb.decode_frame(frame)[1] == b"hello")

# JS syntax
r = subprocess.run(["node", "--check", os.path.join(ROOT, "sparse/sparse_bundle_integration.js")],
                   capture_output=True, text=True)
check("node --check sparse js", r.returncode == 0, r.stderr.strip()[:200])

# Shell syntax
r = subprocess.run(["bash", "-n", os.path.join(ROOT, "ios/detect_ios.sh")],
                   capture_output=True, text=True)
check("bash -n detect_ios.sh", r.returncode == 0, r.stderr.strip()[:200])

# Java structure (javac unavailable in staging env -> compile unverified)
for rel, cls in [("java/CrossPlatformBridge.java", "CrossPlatformBridge"),
                 ("java/HardwareAbstractionLayer.java", "HardwareAbstractionLayer")]:
    src = open(os.path.join(ROOT, rel)).read()
    check("java structure " + cls, cls in src and src.count("{") == src.count("}"))

# Solidity structure (solc unavailable -> compile unverified)
for rel in ["blockchain/contracts/QuantumGovernance.sol",
            "blockchain/contracts/ConsciousnessToken.sol",
            "blockchain/contracts/GaiaDAO.sol"]:
    src = open(os.path.join(ROOT, rel)).read()
    check("sol structure " + os.path.basename(rel),
          "SPDX-License-Identifier" in src and "pragma solidity ^0.8.20;" in src
          and "contract " in src and src.count("{") == src.count("}"))

# No secret-shaped material
bad = re.compile(r"(BEGIN (RSA |EC )?PRIVATE KEY|seed\s*phrase\s*[:=]|mnemonic\s*[:=])", re.I)
hits = []
for dirpath, _, names in os.walk(ROOT):
    if "__pycache__" in dirpath: continue
    for n in names:
        p = os.path.join(dirpath, n)
        try: text = open(p, encoding="utf-8", errors="ignore").read()
        except OSError: continue
        if bad.search(text) and "validate.py" not in p: hits.append(p)
check("no secret material", not hits, ",".join(hits))

print("RESULT:", "ALL PASS" if not fails else f"{len(fails)} FAILURES")
sys.exit(1 if fails else 0)
