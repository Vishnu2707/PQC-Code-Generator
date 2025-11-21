# PQC Lab 1 — Implement Hybrid TLS (Kyber + ECDHE)

Goal: start with a **“classic only”** TLS endpoint running in Docker and
"fix" it by switching the config to a **simulated hybrid Kyber + ECDHE** setup.

In a real deployment, this would use an OQS-enabled web server with
hybrid key exchange. Here we keep it runnable on any laptop while still
teaching the TLS / Docker flow and config changes.

---

## 1. Prerequisites

- Docker Desktop installed and running
- Basic terminal usage
- OpenSSL available (`openssl version`)
- `curl` installed

---

## 2. Folder layout

You should see:

```text
lab1_hybrid_tls/
  docker-compose.yml
  nginx/
    classic.conf     # "broken" TLS: classic only
    hybrid.conf      # "fixed" TLS: simulated hybrid config
  app/
    index.html
  certs/
    (empty for now)
