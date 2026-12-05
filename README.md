# PQC Arcade 2.0

PQC Arcade is a retro-styled toolkit for learning post-quantum cryptography. Generate example projects, try live API demos, and complete 22 hands-on labs.

## Run locally

Use Python 3.12 or newer. The deployment pins Python and the package versions in `runtime.txt`, `render.yaml`, and `requirements.txt`.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export DJANGO_DEBUG=true
python manage.py migrate
python manage.py runserver
```

The generator and lab pages work with the Python dependencies. The live KEM and signature demos also need native liboqs 0.16.0. Install it with the options in `scripts/build-render.sh`, then set `OQS_INSTALL_PATH` to the install prefix.

## Explore

| Feature | Route |
| --- | --- |
| Generator and ZIP export | `/generator/` |
| API Playground | `/api-playground/` |
| Algorithm and compatibility catalog | `/api/algorithms/` |
| OpenAPI schema | `/api/schema/` |
| Labs and completion badges | `/labs/` |
| Game Manual and SDK download | `/docs/` |
| Research Logs | `/blog/` |
| Developer profile | `/developer/` |

The generator lists valid algorithm, language, and use-case combinations. It covers ML-KEM (formerly Kyber), ML-DSA, SLH-DSA, and selected hybrid and experimental profiles. Generated projects include use instructions and pinned dependencies where applicable. See the [SDK guide](sdk/README.md) for Python, Node, and Go examples.

Lab credentials record quiz completion. Before enabling issuance in production, set `PQC_DATABASE_PATH` to a SQLite file on durable storage. The same database stores the service-wide demo quota.

## Verify

With native liboqs configured, run the checks below. The live smoke test also checks downloads, quiz completion, and certificate verification. Use a development database.

```sh
python manage.py check
python manage.py test
python scripts/smoke.py http://127.0.0.1:8000
```

Render builds liboqs and collects static assets via `scripts/build-render.sh`, then applies migrations and starts Gunicorn. See [security reporting](SECURITY.md) and the [release plan](UPDATE_PLAN.md) for outstanding verification items.
