from django.shortcuts import render
from django.http import HttpResponse, Http404
from django.views.decorators.http import require_POST
from .pqc_codegen import CodeGenConfig, generate_code
from .utils_zip import make_zip_from_files
from django.http import JsonResponse
from django.http import JsonResponse, HttpResponseBadRequest
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
import json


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

def download_zip(request):
    if request.method != "POST":
        raise Http404("Invalid request")

    language = request.POST.get("language", "python")
    algorithm = request.POST.get("algorithm")
    use_case = request.POST.get("use_case", "kem")

    config = CodeGenConfig(
        language=language,
        algorithm=algorithm,
        use_case=use_case
    )

    result = generate_code(config)

    zip_bytes = make_zip_from_files(result.files)

    response = HttpResponse(zip_bytes, content_type="application/zip")
    response["Content-Disposition"] = f'attachment; filename="{algorithm}_code.zip"'
    return response

@require_POST
def htmx_generate(request):
    """
    HTMX endpoint to generate PQC code live.
    Returns partial HTML for the output panel.
    """

    # Extract values safely
    language = request.POST.get("language")
    algorithm = request.POST.get("algorithm")
    use_case = request.POST.get("use_case", "general")

    # Validate — algorithm & language must not be None
    if not language or not algorithm:
        return render(request, "partials/generated_code.html", {
            "error": "Missing algorithm or language.",
        })

    # Build config
    config = CodeGenConfig(
        language=language,
        algorithm=algorithm,
        use_case=use_case
    )

    # Generate all code
    result = generate_code(config)

    # Extract filenames from result.files dict
    # (This structure matches your updated generated_code.html)
    files = result.files

    # main filename = the first key in dict (e.g., "kyber_kem_demo.py")
    main_filename = list(files.keys())[0]

    context = {
        "result": {
            "main_filename": main_filename,
            "files": {
                "main": files[main_filename],
                "tests": files.get("tests.py"),
                "readme": files.get("README.md"),
                "requirements": files.get("requirements.txt"),
            }
        }
    }

    return render(request, "partials/generated_code.html", context)
    
@csrf_exempt
@require_POST
def api_generate_code(request):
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

    return JsonResponse(
        {
            "config": {
                "algorithm": result.config.algorithm,
                "language": result.config.language,
                "use_case": result.config.use_case,
            },
            "files": result.files,
        }
    )