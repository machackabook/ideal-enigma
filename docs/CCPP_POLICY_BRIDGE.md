# UNIOMNI / CRYPTIC CCPP Bridge

UNIOMNI can submit a bounded, local computation request to the canonical
Cryptic Computation Procedures and Policy module in a separately reviewed
CRYPTIC checkout. The bridge does not duplicate the policy implementation and
does not execute code from the manifest.

## Request contract

```json
{
  "schema": "UNIOMNI-CCPP-REQUEST/1",
  "context": {
    "actor_id": "local-operator",
    "authenticated": true,
    "capabilities": ["compute.mine"],
    "scope": "local/mining",
    "source_id": "work-item:example",
    "source_digest": "<sha256 of the input file>",
    "classification": "INTERNAL",
    "max_input_bytes": 1048576,
    "max_steps": 100000,
    "max_workers": 4
  },
  "request": {
    "operation": "mine",
    "algorithm_id": "hccgn-work-v1",
    "input_size": 128,
    "requested_steps": 1000,
    "workers": 1,
    "external_destination": false
  }
}
```

The source digest and input size must match the actual file passed to the
bridge. Identity and capability fields must be produced by a trusted local
authority; setting authenticated=true in a hand-written manifest is not an
authentication mechanism.

## Run

```bash
export CRYPTIC_ROOT="$HOME/src/CRYPTIC"
python3 tools/ccpp_bridge.py \
  --manifest request.ccpp.json \
  --input work-item.bin
```

Exit status 0 means the canonical CCPP preflight admitted the request; 3 means
the request was held; 2 means the request or local integration could not be
evaluated. A preflight admission is not proof that later computation succeeded.
The actual miner, pool service, SOS command, or other executor must use the
CRYPTIC policy adapter and independently verify its result before promotion.

The bridge is local-only. It does not upload input, access ChatGPT or Gemini
history, read browser tabs, discover other devices, or grant host privileges.
A separate authorized history-ingestion and SOS capability workflow is
required for those operations.
