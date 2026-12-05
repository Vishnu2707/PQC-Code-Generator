# PQC Arcade SDKs

The Python, Node and Go clients cover generation, discovery, ephemeral KEM
and signature demos, and the OpenAPI document. Demos use a shared quota and
return HTTP 429 when the service reaches it.

Run a local Arcade server first. Set `PQC_ARCADE_URL` if it uses a base URL
other than `http://127.0.0.1:8000`.

| Client | Smoke test |
| --- | --- |
| Python 3.12+ | `python sdk/python/test_client.py` |
| Node 22+ | `npm --prefix sdk/node test` |
| Go 1.22+ | `cd sdk/go && go run ./examples` |

Use canonical algorithm IDs in new requests. The generation endpoint still
accepts the previous generation IDs and returns the requested ID in its config.
