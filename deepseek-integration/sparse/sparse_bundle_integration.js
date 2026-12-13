// Copyright: The Architect / Nexus / Cryptic News LLC / Project: The Nexus Generation: GaiaSSoul / SERIES: The Nexus of Gaia / ID: 137451921129154222|040592|433855274 / © 2026 The Architect / Cryptic News LLC. All Rights Reserved.
"use strict";
/* Sparse-bundle integration (fresh reconstruction).
   A bundle is a directory: manifest.json + payload files. Paths are
   confined to the bundle root; hashes are verified before use. */
const fs = require("fs");
const fsp = require("fs/promises");
const path = require("path");
const crypto = require("crypto");

function safeJoin(root, rel) {
  if (typeof rel !== "string" || !rel) throw new Error("invalid bundle path");
  const resolvedRoot = path.resolve(root);
  const resolved = path.resolve(resolvedRoot, rel);
  if (resolved !== resolvedRoot && !resolved.startsWith(resolvedRoot + path.sep)) {
    throw new Error("bundle path escapes root: " + rel);
  }
  return resolved;
}

async function sha256File(file) {
  const hash = crypto.createHash("sha256");
  await new Promise((resolve, reject) => {
    const stream = fs.createReadStream(file);
    stream.on("data", (chunk) => hash.update(chunk));
    stream.on("error", reject);
    stream.on("end", resolve);
  });
  return hash.digest("hex");
}

async function createBundle(root, entries) {
  await fsp.mkdir(root, { recursive: true });
  const manifest = { format: "ideal-enigma-sparse-bundle", version: 1,
                      created: new Date().toISOString(), entries: [] };
  for (const entry of entries) {
    const dest = safeJoin(root, entry.path);
    await fsp.mkdir(path.dirname(dest), { recursive: true });
    await fsp.writeFile(dest, entry.content);
    const stat = await fsp.stat(dest);
    manifest.entries.push({ path: entry.path, size: stat.size,
                             sha256: await sha256File(dest) });
  }
  await fsp.writeFile(safeJoin(root, "manifest.json"),
                      JSON.stringify(manifest, null, 2) + "\n");
  return manifest;
}

async function verifyBundle(root) {
  let manifest;
  try {
    manifest = JSON.parse(await fsp.readFile(safeJoin(root, "manifest.json"), "utf8"));
  } catch (err) {
    return { ok: false, error: "manifest unreadable: " + err.message, checked: 0 };
  }
  if (manifest.format !== "ideal-enigma-sparse-bundle" || !Array.isArray(manifest.entries)) {
    return { ok: false, error: "manifest format mismatch", checked: 0 };
  }
  let checked = 0;
  for (const entry of manifest.entries) {
    let file;
    try { file = safeJoin(root, entry.path); }
    catch (err) { return { ok: false, error: err.message, checked }; }
    let digest;
    try { digest = await sha256File(file); }
    catch (err) { return { ok: false, error: "missing " + entry.path, checked }; }
    if (digest !== entry.sha256) {
      return { ok: false, error: "hash mismatch " + entry.path, checked };
    }
    checked += 1;
  }
  return { ok: true, checked };
}

async function main(argv) {
  const [command, root] = argv;
  if (command === "verify" && root) {
    const result = await verifyBundle(root);
    console.log(JSON.stringify(result));
    return result.ok ? 0 : 1;
  }
  console.error("usage: sparse_bundle_integration.js verify <bundle-root>");
  return 2;
}

if (require.main === module) {
  main(process.argv.slice(2)).then((code) => process.exit(code))
    .catch((err) => { console.error(err.message); process.exit(1); });
}
module.exports = { safeJoin, sha256File, createBundle, verifyBundle };
