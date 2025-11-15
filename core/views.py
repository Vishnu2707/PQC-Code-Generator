from django.shortcuts import render
from django.http import HttpResponse, Http404, JsonResponse, HttpResponseBadRequest
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from .pqc_codegen import CodeGenConfig, generate_code
from .utils_zip import make_zip_from_files
import json


# ------------------------------------------------------------
# Basic page views
# ------------------------------------------------------------

def home_view(request):
    return render(request, "home.html")

def generator_view(request):
    return render(request, "generator.html")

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

    result = generate_code(config)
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

    result = generate_code(config)
    files = result.files

    # ALWAYS use main.py
    context = {
        "result": {
            "main_filename": "main.py",
            "files": {
                "main": files.get("main.py"),
                "tests": files.get("tests.py"),
                "readme": files.get("README.md"),
                "requirements": files.get("requirements.txt"),
            }
        }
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

    try:
        data = json.loads(request.body.decode("utf-8"))
    except json.JSONDecodeError:
        return HttpResponseBadRequest("Invalid JSON")

    algorithm = data.get("algorithm")
    language = data.get("language")
    use_case = data.get("use_case")

    if not all([algorithm, language, use_case]):
        return HttpResponseBadRequest("Missing algorithm/language/use_case")

    cfg = CodeGenConfig(
        algorithm=algorithm,
        language=language,
        use_case=use_case,
    )

    result = generate_code(cfg)

    return JsonResponse({
        "config": {
            "algorithm": result.config.algorithm,
            "language": result.config.language,
            "use_case": result.config.use_case,
        },
        "files": result.files,
    })

def api_playground_view(request):
    return render(request, "api_client.html")

