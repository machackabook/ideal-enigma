# OmniVoid Engine

OmniVoid is the application-absorption and capability-routing subsystem of UNIOMNI.

## Dependency authority

The dependency source of truth is the private [machackabook/scriptures](https://github.com/machackabook/scriptures) repository, especially the platform-specific installers in [scriptures/dependencies](https://github.com/machackabook/scriptures/tree/main/dependencies). The initial engine uses Python's standard library only. Third-party tools are discovered and invoked from their installed host environment; proprietary application binaries are not copied into the repository.

Set OMNI_SCRIPTURES_DEPS_DIR to the local path of scriptures/dependencies if you want omni deps show to report the local checkout and enumerate its platform installers.

## Install and start

From a UNIOMNI checkout:

    python3 tools/omni.py --help
    python3 tools/omni.py serve --port 6081

The server binds only to 127.0.0.1. It creates a local token at OMNIVOID_HOME/state/web-token (default: ~/Æ/omnivoid/state/web-token). Open the printed URL and paste the token into the Absorb Void panel.

## Absorption pipeline

1. The browser sends the ZIP as a raw request body with Content-Length; the server reads it in bounded chunks.
2. The ZIP is staged in the private incoming directory and SHA-256 hashed.
3. Every member path, symlink flag, encryption flag, entry count, expanded size and compression ratio is checked before extraction.
4. The original ZIP and every extracted file are stored in a content-addressed SHA-256 object store.
5. An app folder is assembled from those immutable objects. The manifest preserves all files, including styles and assets.
6. Language and capability indexes are produced from source extensions and declared package/build manifests.
7. A hash-chained event receipt records the absorption.

Each file is classified as source, binary, asset or other. CSS, maps, documentation and media are de-prioritized in the functional source index, not deleted. Original archive bytes, binary objects and the extracted file tree remain available.

## CLI

    python3 tools/omni.py absorb ~/Downloads/application.zip
    python3 tools/omni.py list
    python3 tools/omni.py inspect APP_ID
    python3 tools/omni.py verify APP_ID
    python3 tools/omni.py alias add editor-build APP_ID npm:build
    python3 tools/omni.py trust APP_ID --sha256 EXACT_ARCHIVE_SHA256
    python3 tools/omni.py call editor-build
    python3 tools/omni.py unzip all ~/Downloads
    python3 tools/omni.py update all repos --repos-root ~/src
    python3 tools/omni.py deps show
    python3 tools/omni.py install homebrew

omni unzip all never overwrites an existing destination. omni update all repos only fast-forwards clean Git working trees with an upstream configured; dirty, detached or untracked repositories are not reset or force-pushed.

## Capability trust boundary

Absorption and indexing never execute imported code. Capabilities are discovered from package manifests (currently npm scripts and bins, Make targets, Cargo/Go entry points and Python project scripts). Aliases point to declared capabilities only.

Execution requires:
- an explicit alias;
- explicit trust of the exact archive SHA-256;
- a fresh object verification;
- a runner in the fixed allowlist;
- a bounded timeout.

This is an execution gate, not an OS sandbox. Trusting a package authorizes its declared build or run command to execute with the local user's permissions. Only trust software you have reviewed. No automatic dependency installation, privilege elevation, background execution, or network exposure is enabled.

## Limits

- ZIP only in the first absorption adapter.
- Upload cap: 256 MiB; expanded content cap: 2 GiB; 20,000 entries; 200:1 maximum per-entry compression ratio.
- The local panel accepts Content-Length uploads, not chunked transfer encoding.
- The reader offers bounded incremental reads; it is not aiohttp's asynchronous StreamReader and does not expose its event-loop waiter or HTTP transfer-chunk internals.
- Multi-language indexing is metadata discovery, not a claim that one runtime can execute every language. Each capability still requires its corresponding host toolchain.
- Binary objects are content-addressed and retained; source attribution and upstream licenses remain attached to each absorbed package's provenance review.
