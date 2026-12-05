from io import StringIO
from pathlib import Path

from django.shortcuts import render
from django.http import HttpResponse, Http404, JsonResponse, HttpResponseBadRequest
from django.urls import reverse
from django.utils.xmlutils import SimplerXMLGenerator
from django.views.decorators.http import require_GET, require_POST
from django.views.decorators.csrf import csrf_exempt
from .lab_catalog import LABS
from .pqc_codegen import ALGORITHM_LABELS, COMPATIBILITY, LANGUAGES, USE_CASES, CodeGenConfig, generate_code
from .utils_zip import make_zip_from_files
from .api import read_object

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

@require_GET
def download_sdk(request):
    sdk = Path(__file__).resolve().parents[1] / "sdk"
    sources = (
        "README.md", "python/pqc_arcade_client.py", "python/test_client.py",
        "node/pqc_arcade.js", "node/test.mjs", "node/package.json", "node/package-lock.json",
        "go/client.go", "go/go.mod", "go/examples/main.go",
    )
    files = {f"sdk/{name}": (sdk / name).read_text(encoding="utf-8") for name in sources}
    return HttpResponse(make_zip_from_files(files), content_type="application/zip", headers={
        "Content-Disposition": 'attachment; filename="pqc-arcade-sdk.zip"',
    })


def blog_list_view(request):
    return render(request, "blog_list.html")

def developer_view(request):
    return render(request, "developer.html")


@require_GET
def sitemap_view(request):
    pages = ("home", "generator", "api_playground", "labs_list", "docs", "blog", "developer")
    paths = [reverse(page) for page in pages]
    paths.extend(reverse("lab_detail", args=[lab["slug"]]) for lab in LABS)
    output = StringIO()
    xml = SimplerXMLGenerator(output, encoding="utf-8")
    xml.startDocument()
    xml.startElement("urlset", {"xmlns": "http://www.sitemaps.org/schemas/sitemap/0.9"})
    for path in paths:
        xml.startElement("url", {})
        xml.addQuickElement("loc", f"https://pqcarcade.com{path}")
        xml.endElement("url")
    xml.endElement("urlset")
    xml.endDocument()
    return HttpResponse(output.getvalue(), content_type="application/xml")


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
