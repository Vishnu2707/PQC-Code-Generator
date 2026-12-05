# PQC Arcade 2.0 update plan

Audit date: 5 December 2026. Implementation requires owner approval. The checkout is already on `pqc-arcade-2.0` tracking `origin/pqc-arcade-2.0`. The working tree already contains a change from `pqcrypto==0.3.0` to `pqcrypto>=1.0` in `requirements.txt`. Resolve that line as part of the approved Phase 0 dependency change.

## Pages, routes, views and templates

| URL or entry point | View and template | Current gaps |
| --- | --- | --- |
| `/` | `home_view`, `home.html` | Version 1.0.0, Kyber/Dilithium readiness copy, legacy generator preview, old terminal branding and Powered by box. |
| `/generator/` | `generator_view`, `generator.html` | Six legacy algorithm IDs, Python only, five use cases, Python-specific previews and legacy copy. |
| `/htmx/generate/` POST | `htmx_generate`, `partials/generated_code.html` | Fixed `main.py`, `tests.py`, README and requirements slots. Missing-field error only. The preview needs language-aware file handling and errors for unsupported combinations. |
| `/download-zip/` POST | `download_zip`, no template | Accepts form values directly. Uses the requested algorithm in the filename. Share validation and archive naming with preview and API. |
| `/api-playground/` | `api_playground_view`, `api_client.html` | Old branding, IDs and presets. Examples and response display only cover generation. |
| `/api/generate/` POST | `api_generate_code`, no template | Existing JSON contract has `config` and `files`. Validation assumes an object with suitable string fields. Unknown algorithms can raise errors. Language support is unchecked. No rate limit. |
| `/labs/` | `labs_list_view`, `labs_list.html` | Five inline entries. Only Lab 1 has full content. Old titles and tags. |
| `/labs/<slug:slug>/` | `lab_detail_view`, `lab_detail.html` | Lab 1 hardcodes TLS steps, media, flashcards, badge, external ZIP and instructor notes. Other labs show a placeholder. Downloadable badge does not establish completion. Preserve existing inbound lab URLs with aliases where slugs change. |
| `/docs/` | `docs_view`, `docs.html` | Manual 1.0 and outdated quickstart, SDK, errors, security notes, PQC intro, RSA/ECC, threat model, algorithm sections, use cases, migration, hybrid crypto, CI/CD, API security, signing, deployment, do's and don'ts, diagrams, media, glossary and author section. The API section must distinguish KEM key establishment from authentication. Preserve useful section anchors. |
| `/blog/` | `blog_list_view`, `blog_list.html` | Current cartridges include MDPI, Zenodo, a local draft PDF and a coming-soon card. Replace with the four supplied publication titles. |
| `/developer/` | `developer_view`, `developer.html` | Old founder role, biography, terminal text, skills, teaching, research and project cards. GitHub fetch shows starred repos, so it cannot serve as the curated featured work list. |
| `/admin/` and Django admin subroutes | Django admin via `config/urls.py` | Framework-owned UI. Verify login redirect and static assets after upgrading Django. |
| Shared shell | `base.html` | Preserve nav, colours, typography, cards and shadows. Replace footer branding and 2025 copyright, audit metadata and shared text. Check duplicate desktop/mobile game trigger IDs, focus and keyboard use. Shell uses Google Fonts, Tailwind CDN, Flowbite and HTMX. |
| Shared game overlay | `noob_game.html`, included by `base.html` | No dedicated route. Refresh its concepts and visible punctuation. Preserve the existing game layout and interactions. |

`core/urls.py` declares the app routes. `config/urls.py` mounts them and admin. There are no current discovery, crypto demo, schema, lab pack, certificate verification or sitemap routes.

## Source and asset inventory

| Files | Audit and planned handling |
| --- | --- |
| `core/views.py`, `core/pqc_codegen.py`, `core/utils_zip.py` | Inline lab metadata and Python-only code generation. The current generator maps three old Kyber and three old Dilithium IDs to standardized pqcrypto modules. Generated comments, manifests, scenario bodies and tests need revision. Reuse the ZIP helper for validated file maps. |
| `core/tests.py`, `core/models.py`, `core/admin.py`, `core/migrations/__init__.py`, `core/apps.py`, `core/__init__.py` | Empty test coverage and no app models or migrations. Add phase-specific tests. Add persistence with a migration if used for lab certificates. |
| `manage.py`, `config/__init__.py`, `config/asgi.py`, `config/wsgi.py`, `config/settings.py` | Keep Django entry points. Replace obsolete static storage setting with Django 5.2 configuration. SQLite currently lives inside the app checkout. Verify a persistent production store before issuing public credentials. |
| `requirements.txt`, `runtime.txt`, `render.yaml`, `Procfile`, `redeploy.txt` | Django currently targets 4.2 and Render uses Python 3.11.6. Render installs requirements, collects static and starts Gunicorn. Align version pins and test the production startup path. |
| `README.md`, `CONTRIBUTING.md`, `SECURITY.md`, `LICENSE`, `.gitignore` | README has old branding, setup, API examples and screenshots. Align contributor and reporting instructions with current workflows. Preserve licensing. Add CHANGELOG and exclude generated artifacts. |
| `sdk/python/quardian_pqc_client.py`, `sdk/python/test_client.py` | Rename branded module and update imports, examples, defaults and tests. |
| `sdk/node/quardian.js`, `sdk/node/test.mjs`, `sdk/node/package.json`, `sdk/node/package-lock.json` | Rename branded entry point and package metadata. Update requests, examples, tests and lockfile. |
| `sdk/go/client.go`, `sdk/go/examples/main.go`, `sdk/go/go.mod`, `sdk/go/go.sum` | Old module branding and generation examples. Update SDK coverage and verify module resolution. |
| `static/js/noob_game.js` | Revise stale teaching claims, terminology and punctuation. Check mobile controls. |
| `static/labs/lab1_hybrid_tls/README.md`, `flashcards.json` | Replace draft-era handshake instructions and questions with tested X25519MLKEM768 material. |
| `static/labs/lab1_hybrid_tls/badge.png` | Use as the visual reference for consistent SVG awards. |
| `static/labs/lab1_hybrid_tls/lab1.m4a`, `lab1.mp4` | Review narration and on-screen text. Use media slots with honest placeholders where verified replacements are pending. |
| `static/media/pqc_audio.m4a`, `pqc_video.mp4` | Review against revised manual. Replace or show placeholders where facts or branding are outdated. |
| `static/media/PQC-Draft.pdf` | Old blog draft uses pre-standard names and contains an email address. Remove it from public static output and remove stale collected copies. |
| `static/media/pqc-arcade-emblem.png`, `vishnu.jpg` | Preserve emblem and headshot. Check alt text and artwork for release suitability. |
| `assets/Api.png`, `Blog.png`, `Developer.png`, `Docs.png`, `Generator.png`, `Home.png` | README screenshot set. Refresh after page updates and use as visual regression references. |
| `staticfiles/` | 534 tracked build products: 500 Django admin files, two game script files, 20 Lab 1 files, 11 media files and one manifest. Contains stale lab HTML, nginx configs, Compose, a bundled TLS key and certificate, and duplicate public PDF copies. Inspect for dependencies before removing tracked copies. Regenerate static files from source and generate lab keys locally. |
| Tracked `sdk/node/node_modules/` and Python `__pycache__/` | Dependency and bytecode output. Remove tracked generated copies after confirming manifests and clean installs reproduce what callers need. |

Audio and video verification remains pending. Third-party and generated files are inventoried by tree. Their authored source and build inputs determine the changes.

## Delivery sequence

0. **Boot and dependency repair.** Pin Django 5.2 LTS and resolved dependencies. Check clean installs on macOS and Render-compatible Linux. Drop the host pqcrypto dependency if no runtime import needs it. Check existing generated examples independently so the host fix does not silently break downloads. Validate a pinned `liboqs-python` and matching native liboqs for subsequent generation and demo phases. Install the native dependency at build time for production demos. Verify migrations, static collection, all public pages, admin redirect, preview, JSON generation and ZIP. Commit and push Phase 0 before Phase 1 edits.
1. **Generator.** Add a shared compatibility catalog for algorithm, language and use case. Include the three ML-KEM and three ML-DSA variants, four requested SLH-DSA variants, experimental Falcon/HQC and the two hybrid profiles. Support Python, Go, Rust, JavaScript/TypeScript, Java and C where the selected pinned implementation supports the profile. Cover General, API encryption, TLS handshake, file signing, key exchange, code/firmware signing, JWT/COSE, certificates and crypto agility. Validate the same matrix on the server and in the UI. Emit runnable source or config, tests, a README with sizes and security notes, and pinned dependency manifests. Generate every supported combination in CI, execute Python examples and tests, and verify the remaining toolchain examples before enabling them. Refresh the home preview and 2.0.0 status.
2. **API Playground.** Preserve legacy generation IDs and verify existing request and response compatibility with SDK fixtures. Add GET `/api/algorithms/`, POST `/api/kem/demo`, POST `/api/sign/demo` and `/api/schema/`. Use ephemeral keys and return verification results, byte sizes and elapsed time. Validate object shape, body size and combinations before work. Rate-limit expensive calls using a backend shared across production workers and verify Render proxy handling. Update presets, preview, cURL, Python, JavaScript and Go examples.
3. **Labs and certificates.** Use a data file per lab with one detail template. Preserve Lab 1's existing header, four-step structure, cards, media, flashcards, downloads and instructor notes. Build all 22 proposed topics in order: TLS, CI/CD signing, blockchain, harvest-now-decrypt-later, generator, CBOM, ML-KEM intuition, SLH-DSA, LMS/XMSS, X.509, SSH, VPN, Sigstore, JWT/COSE, crypto agility, side-channel defence, benchmarking, Tamarin, KAT and defensive parser testing, migration roadmap, QKD and IoT. Keep side-channel work focused on constant-time engineering and defensive verification. Use known-answer tests, valid test vectors and rejection tests for signature verification. Each lab gets objectives, prerequisites, step-by-step tasks with expected output, verification, 15 to 30 flashcards, quiz, troubleshooting, references and LinkedIn share text. Add `labs/labNN/` packs, Compose where useful, a reproducible ZIP script and SVG badges. Track progress with sessions, issue a unique per-lab credential after server-side completion checks, and expose a public verification page backed by durable issuance records. Label the credential as lab completion and document what is checked.
4. **Docs and SDKs.** Rewrite every existing section listed above for Game Manual 2.0. Add missing SLH-DSA and HQC coverage, standards and timelines, crypto agility, CBOM and further reading. Rename the author section and update the index. Test Python, Node and Go SDKs against the current API.
5. **Research Logs.** Use the four author-supplied titles for Tamarin migration verification, KAT-seeded liboqs fuzzing, Docker/IoT security and Ansible/Kubernetes infrastructure. Add `TODO(verify)` for each venue, year and publication link. Preserve the cartridge layout.
6. **Developer profile and branding.** Use the supplied London title and biography, including energy, telecoms, the £2.5m consortium, standards and open-source roles, research disclosures, venues and teaching. Update the terminal, ASCII skills, research, teaching and active projects. Feature liboqs, oqs-provider, OWASP Quantum Security, openshield, quantum-safe-devops-pipeline and lattence with verified links. Add GitHub, LinkedIn and portfolio. Flag Quentangle and any missing link for verification. Replace the home branding card with links to GitHub and Developer. Set the shared footer to “© 2026 PQC Arcade · Built by Vishnu Ajith” and link GitHub. Audit source, metadata, SDKs, docs, downloadable material and static output for old branding and public contact details.
7. **Release.** Verify sitewide 2.0.0 branding and 2026 footer, sitemap, metadata and OG previews. Inspect mobile and desktop layouts with the existing CSS classes, fonts and navigation. Check accessibility, run Lighthouse and scan rendered copy, HTML entities, scripts and bundles for em dashes. Update README, CHANGELOG, SECURITY.md, dependency pins, Python 3.12+ and Render config. Open the branch PR into `main` after the final push, with results and the `TODO(verify)` list.

After each approved phase, run `python manage.py check` and `python manage.py test`. Start a local server and smoke-test every current page and the affected POST/download routes. Verify static assets and feature-specific acceptance tests. Commit the phase and run `git push origin pqc-arcade-2.0` only after those checks pass.

## Standards and dependency evidence

- Use FIPS 203, 204 and 205 names and parameters. Mention “formerly Kyber” once on each page that discusses ML-KEM. Keep old IDs at the compatibility boundary. Source LMS and XMSS from SP 800-208. [NIST PQC standards](https://csrc.nist.gov/projects/post-quantum-cryptography) · [SP 800-208](https://csrc.nist.gov/pubs/sp/800/208/final)
- HQC is a selected backup KEM as of March 2025 and is still experimental in example code. FIPS 206 is in development. Label available Falcon-512 implementations experimental and identify their actual format. Recheck publication status and implementation interoperability before release. [NIST HQC selection](https://www.nist.gov/news-events/news/2025/03/nist-selects-hqc-fifth-algorithm-post-quantum-encryption) · [NIST FN-DSA plan](https://groups.google.com/a/list.nist.gov/g/pqc-forum/c/7z-y5qp-W2Y/m/hzMIayRCBQAJ)
- X25519MLKEM768 is specified in RFC 10024. Remove draft group names from teaching material. Verify browser, Cloudflare and OpenSSL defaults per version and deployment context. Check Lab 1 with the actual nginx-linked OpenSSL version and verify certificate trust and the negotiated TLS group. [RFC 10024](https://www.rfc-editor.org/rfc/rfc10024.html) · [NCSC TLS guidance](https://www.ncsc.gov.uk/guidance/using-tls-to-protect-data)
- Use RFC 9881 for ML-DSA in X.509, RFC 10073 for the ML-DSA-65/Ed25519 composite profile and RFC 9964 for ML-DSA in JOSE/COSE. Enable only combinations with verified encoding and interoperability. Keep the TLS profile distinct from standalone KEM and AEAD examples. [RFC 9881](https://www.rfc-editor.org/rfc/rfc9881.html) · [RFC 10073](https://www.rfc-editor.org/rfc/rfc10073.html) · [RFC 9964](https://www.rfc-editor.org/rfc/rfc9964.html)
- Use final NIST IR 8547 from October 2026. Check the conditions and scope of the 2030/2035 dates before publishing tables. Give CNSA 2.0 its own scope, and distinguish it from NCSC's 2028/2031/2035 milestones and the EU roadmap. [NIST IR 8547](https://csrc.nist.gov/pubs/ir/8547/final) · [NCSC milestones](https://www.ncsc.gov.uk/guidance/pqc-migration-timelines) · [EU roadmap](https://digital-strategy.ec.europa.eu/en/policies/post-quantum-cryptography)
- PyPI lists `pqcrypto==0.3.0`. The exact install failure still needs reproduction against the active Python, platform and package index. PyPI also lists `liboqs-python`, which needs a matching native library. Verify the native `cryptography` and OpenSSL API versions before publishing examples. [pqcrypto 0.3.0](https://pypi.org/project/pqcrypto/0.3.0/) · [liboqs-python releases](https://github.com/open-quantum-safe/liboqs-python/releases)

## Progress

| Phase | Status |
| --- | --- |
| 0. Boot | Pushed as `cbf4609`. Python 3.12 and Django 5.2 are active. Phase 2 adds the deferred production liboqs build. |
| 1. Generator | Pushed as `3ae66a6`. Its Linux CI failed at OpenSSL certificate setup. Phase 2 makes the OpenSSL config explicit. TODO(verify) confirm the replacement hosted CI run. |
| 2. API Playground | Implemented. Local Django check, six tests and live HTTP smoke passed. The Render build script and demo tests passed in Linux ARM64. Quota is service-wide (120 demos/minute) in the shared SQLite database, independent of proxy headers. TODO(verify) live Render build and proxy behavior before configuring any per-client quota. |
| 3. Labs | Next. Five legacy cards and one full lab exist. Add all 22 packs and completion checks. TODO(verify) identify durable production storage before enabling public issuance. |
| 4. Docs and SDKs | Pending. |
| 5. Research Logs | Pending. Four exact titles supplied in the resume brief. |
| 6. Developer profile and branding | Pending. Home author card already updated. |
| 7. Release | Pending. |

The full brief was supplied in chat. There is no checked-in brief file.
