from django.shortcuts import render
from django.http import HttpResponse, Http404, JsonResponse, HttpResponseBadRequest
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from .pqc_codegen import ALGORITHM_LABELS, COMPATIBILITY, LANGUAGES, USE_CASES, CodeGenConfig, generate_code
from .utils_zip import make_zip_from_files
from .api import read_object

LABS = [
    {
        "slug": "hybrid-tls-kyber-ecdhe",
        "title": "PQC Lab 1 — Implement Hybrid TLS (Kyber + ECDHE)",
        "duration": "30–60 minutes",
        "difficulty": "Intermediate",
        "tags": ["TLS", "Kyber", "Hybrid", "Docker"],
        "summary": "Fix a broken TLS endpoint by enabling hybrid key exchange with Kyber + ECDHE.",
        "asset_folder": "labs/lab1_hybrid_tls",
    },
    {
        "slug": "pqc-signing-ci-cd",
        "title": "PQC Lab 2 — PQC Signing in CI/CD",
        "duration": "45–60 minutes",
        "difficulty": "Intermediate",
        "tags": ["CI/CD", "ML-DSA", "Signing"],
        "summary": "Sign build artifacts using ML-DSA and deploy only signed images.",
        "asset_folder": "labs/lab2_signing_cicd",
    },
    {
        "slug": "pqc-blockchain-dilithium",
        "title": "PQC Lab 3 — Blockchain / Distributed Systems PQC Demo",
        "duration": "45–60 minutes",
        "difficulty": "Advanced",
        "tags": ["Blockchain", "Go", "Dilithium2"],
        "summary": "Replace Ed25519 with Dilithium2 in a small Go-based blockchain demo.",
        "asset_folder": "labs/lab3_blockchain_pqc",
    },
    {
        "slug": "break-old-crypto-store-now-decrypt-later",
        "title": "PQC Lab 4 — Break Old Crypto (Store-now-decrypt-later)",
        "duration": "30–45 minutes",
        "difficulty": "Beginner",
        "tags": ["Risk", "RSA-2048", "SNDL"],
        "summary": "Explore the store-now-decrypt-later threat model and quantify risk.",
        "asset_folder": "labs/lab4_sndl",
    },
    {
        "slug": "pqc-code-generator",
        "title": "PQC Lab 5 — PQC Code Generator",
        "duration": "30–45 minutes",
        "difficulty": "Beginner",
        "tags": ["Codegen", "Kyber", "Dilithium", "Falcon"],
        "summary": "Use PQC Arcade to generate hybrid key exchange and signature code.",
        "asset_folder": "labs/lab5_codegen",
    },
]

# ------------------------------------------------------------
# Basic page views
# ------------------------------------------------------------

def home_view(request):
    return render(request, "home.html")

def generator_view(request):
    return render(request, "generator.html", {
        "algorithms": ALGORITHM_LABELS,
        "languages": LANGUAGES,
        "use_cases": USE_CASES,
        "compatibility": COMPATIBILITY,
    })

def docs_view(request):
    return render(request, "docs.html")

def blog_list_view(request):
    return render(request, "blog_list.html")

def developer_view(request):
    return render(request, "developer.html")


# ------------------------------------------------------------
# ZIP download endpoint
# ------------------------------------------------------------

def download_zip(request):
    if request.method != "POST":
        raise Http404("Invalid request")

    algorithm = request.POST.get("algorithm")
    language = request.POST.get("language", "python")
    use_case = request.POST.get("use_case", "general")

    config = CodeGenConfig(
        language=language,
        algorithm=algorithm,
        use_case=use_case,
    )

    try:
        result = generate_code(config)
    except ValueError as exc:
        return HttpResponseBadRequest(str(exc))
    zip_bytes = make_zip_from_files(result.files)

    response = HttpResponse(zip_bytes, content_type="application/zip")
    response["Content-Disposition"] = f'attachment; filename=\"{algorithm}_code.zip\"'
    return response


# ------------------------------------------------------------
# HTMX live preview
# ------------------------------------------------------------

@require_POST
def htmx_generate(request):
    """
    Generates code dynamically for the preview panel.
    """

    language = request.POST.get("language")
    algorithm = request.POST.get("algorithm")
    use_case = request.POST.get("use_case", "general")

    if not language or not algorithm:
        return render(request, "partials/generated_code.html", {
            "error": "Missing algorithm or language."
        })

    config = CodeGenConfig(
        language=language,
        algorithm=algorithm,
        use_case=use_case,
    )

    try:
        result = generate_code(config)
    except ValueError as exc:
        return render(request, "partials/generated_code.html", {"error": str(exc)})

    main, tests, requirements = {
        "go": ("main.go", "main_test.go", "go.mod"),
        "rust": ("src/main.rs", "src/tests.rs", "Cargo.toml"),
        "java": ("Main.java", "TestMain.java", "pom.xml"),
        "javascript": ("main.js", "main.test.js", "package.json"),
        "typescript": ("main.ts", "main.test.ts", "package.json"),
        "c": ("main.c", "tests.cmake", "CMakeLists.txt"),
        "python": ("main.py", "tests.py", "requirements.txt"),
    }[language]
    context = {
        "result": {
            "main_filename": main,
            "tests_filename": tests,
            "requirements_filename": requirements,
            "files": {
                "main": result.files[main],
                "tests": result.files[tests] if request.POST.get("include_tests") else None,
                "readme": result.files["README.md"],
                "requirements": result.files[requirements],
            },
        },
    }

    return render(request, "partials/generated_code.html", context)


# ------------------------------------------------------------
# Public JSON API endpoint (used by Node SDK, Go SDK, frontend)
# ------------------------------------------------------------

@csrf_exempt
@require_POST
def api_generate_code(request):
    """
    POST /api/generate/
    {
        "algorithm": "kyber768",
        "language": "python",
        "use_case": "general"
    }
    """

    data, error = read_object(request)
    if error is not None:
        return error

    algorithm = data.get("algorithm")
    language = data.get("language")
    use_case = data.get("use_case")

    if any(not isinstance(value, str) or not value for value in (algorithm, language, use_case)):
        return HttpResponseBadRequest("Missing or invalid algorithm/language/use_case")

    cfg = CodeGenConfig(
        algorithm=algorithm,
        language=language,
        use_case=use_case,
    )

    try:
        result = generate_code(cfg)
    except ValueError as exc:
        return HttpResponseBadRequest(str(exc))

    return JsonResponse({
        "config": {
            "algorithm": result.config.algorithm,
            "language": result.config.language,
            "use_case": result.config.use_case,
        },
        "files": result.files,
    })

def api_playground_view(request):
    general = {"algorithm": "ml-kem-768", "language": "python", "use_case": "general"}
    kem = {"algorithm": "ml-kem-768"}
    signature = {"algorithm": "ml-dsa-44", "message": "PQC Arcade"}
    return render(request, "api_client.html", {
        "endpoints": [
            {"method": "POST", "path": "/api/generate/", "body": general},
            {"method": "GET", "path": "/api/algorithms/"},
            {"method": "POST", "path": "/api/kem/demo", "body": kem},
            {"method": "POST", "path": "/api/sign/demo", "body": signature},
            {"method": "GET", "path": "/api/schema/"},
        ],
        "presets": [
            {"label": "ML-KEM API encryption", "index": 0, "body": {**general, "use_case": "api_encryption"}},
            {"label": "ML-DSA file signing", "index": 0, "body": {
                **general, "algorithm": "ml-dsa-44", "use_case": "file_signing",
            }},
            {"label": "ML-KEM round trip", "index": 2, "body": kem},
            {"label": "ML-DSA round trip", "index": 3, "body": signature},
        ],
        "extra_clients": [
            {"label": "JavaScript", "id": "jsExample"},
            {"label": "Go", "id": "goExample"},
        ],
    })

def labs_list_view(request):
    return render(request, "labs_list.html", {"labs": LABS})


def lab_detail_view(request, slug):
    lab = next((l for l in LABS if l["slug"] == slug), None)
    if not lab:
        raise Http404("Lab not found")
    return render(request, "lab_detail.html", {"lab": lab})
