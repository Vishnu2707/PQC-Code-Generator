"""Public PQC Arcade JSON endpoints."""

import json
from secrets import compare_digest
from time import perf_counter, time

from django.db import DatabaseError
from django.db.models import F
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST

from .models import DemoBudget
from .pqc_codegen import (
    ALGORITHM_LABELS, COMPATIBILITY, LANGUAGES, LEGACY_ALGORITHMS, USE_CASES,
)

MAX_BODY = 8192
DEMO_LIMIT = 120
KEMS = ("ML-KEM-512", "ML-KEM-768", "ML-KEM-1024")
SIGNATURES = ("ML-DSA-44", "ML-DSA-65", "ML-DSA-87")
DEMOS = {
    "kem": {name.lower(): name for name in KEMS},
    "sign": {name.lower(): name for name in SIGNATURES},
}


def read_object(request):
    """Read bounded input without materializing the whole request."""
    raw = request.read(MAX_BODY + 1)
    if len(raw) > MAX_BODY:
        return None, JsonResponse({"error": "Request exceeds 8192 bytes."}, status=413)
    try:
        data = json.loads(raw)
    except (ValueError, RecursionError):
        data = None
    if not isinstance(data, dict):
        return None, JsonResponse({"error": "Expected a JSON object."}, status=400)
    return data, None


@require_GET
def algorithms(request):
    return JsonResponse({
        "algorithms": ALGORITHM_LABELS,
        "languages": LANGUAGES,
        "use_cases": USE_CASES,
        "compatibility": COMPATIBILITY,
        "legacy_aliases": LEGACY_ALGORITHMS,
        "demos": {kind: list(choices) for kind, choices in DEMOS.items()},
    })


def reserve_demo():
    # Single service-wide budget across workers. Forwarded headers never affect it.
    window = int(time()) // 60
    budget = DemoBudget.objects.filter(pk=1)
    if budget.filter(window__lt=window).update(window=window, used=1):
        return True
    return bool(budget.filter(window=window, used__lt=DEMO_LIMIT).update(used=F("used") + 1))


def run_demo(kind, algorithm, message):
    import oqs

    start = perf_counter()
    if kind == "kem":
        with oqs.KeyEncapsulation(algorithm) as recipient, oqs.KeyEncapsulation(algorithm) as sender:
            public_key = recipient.generate_keypair()
            ciphertext, sent = sender.encap_secret(public_key)
            received = recipient.decap_secret(ciphertext)
            verified = compare_digest(sent, received)
            sizes = {"ciphertext": len(ciphertext), "shared_secret": len(sent)}
            secret_key_bytes = recipient.details["length_secret_key"]
    else:
        with oqs.Signature(algorithm) as signer, oqs.Signature(algorithm) as verifier:
            public_key = signer.generate_keypair()
            signature = signer.sign(message)
            verified = verifier.verify(message, signature, public_key)
            sizes = {
                "signature": len(signature),
                "message": len(message),
            }
            secret_key_bytes = signer.details["length_secret_key"]
    sizes.update(public_key=len(public_key), secret_key=secret_key_bytes)
    return {
        "algorithm": algorithm,
        "verified": verified,
        "bytes": sizes,
        "elapsed_ms": round((perf_counter() - start) * 1000, 3),
    }


@csrf_exempt
@require_POST
def demo(request, kind):
    data, error = read_object(request)
    if error is not None:
        return error
    fields = {"algorithm", "message"} if kind == "sign" else {"algorithm"}
    algorithm = data.get("algorithm")
    if (data.keys() - fields or not isinstance(algorithm, str) or algorithm not in DEMOS[kind]):
        return JsonResponse({"error": "Unsupported algorithm or request fields."}, status=400)
    message = data.get("message", "PQC Arcade demonstration")
    if not isinstance(message, str):
        return JsonResponse({"error": "Message must be a string."}, status=400)
    try:
        message = message.encode("utf-8")
    except UnicodeEncodeError:
        return JsonResponse({"error": "Message must be valid Unicode."}, status=400)
    try:
        allowed = reserve_demo()
    except DatabaseError:
        return JsonResponse({"error": "Demo quota temporarily unavailable."}, status=503)
    if not allowed:
        return JsonResponse(
            {"error": "Demo quota reached."}, status=429,
            headers={"Retry-After": str(60 - int(time()) % 60)},
        )
    return JsonResponse(run_demo(kind, DEMOS[kind][algorithm], message))


def post_operation(name, properties, required, demo_result=False):
    responses = {
        "200": {"description": "Successful response"},
        "400": {"description": "Invalid request"},
        "413": {"description": "Request body exceeds 8192 bytes"},
    }
    if demo_result:
        responses["200"]["content"] = {"application/json": {"schema": {
            "type": "object",
            "required": ["algorithm", "verified", "bytes", "elapsed_ms"],
            "properties": {
                "algorithm": {"type": "string"},
                "verified": {"type": "boolean"},
                "bytes": {"type": "object", "additionalProperties": {"type": "integer"}},
                "elapsed_ms": {"type": "number", "minimum": 0},
            },
        }}}
        responses.update({
            "429": {"description": "Service-wide demo quota reached"},
            "503": {"description": "Quota service unavailable"},
        })
    return {"post": {
        "summary": name,
        "requestBody": {
            "required": True,
            "content": {"application/json": {"schema": {
                "type": "object", "properties": properties, "required": required,
                "additionalProperties": not demo_result,
            }}},
        },
        "responses": responses,
    }}


@require_GET
def schema(request):
    string = {"type": "string"}
    return JsonResponse({
        "openapi": "3.1.0",
        "info": {"title": "PQC Arcade API", "version": "2.0.0"},
        "paths": {
            "/api/generate/": post_operation(
                "Generate a project", {key: string for key in ("algorithm", "language", "use_case")},
                ["algorithm", "language", "use_case"],
            ),
            "/api/algorithms/": {"get": {
                "summary": "List profiles and supported combinations",
                "responses": {"200": {"description": "Compatibility catalog"}},
            }},
            "/api/kem/demo": post_operation(
                "Run ephemeral ML-KEM key establishment",
                {"algorithm": {"type": "string", "enum": list(DEMOS["kem"])}},
                ["algorithm"], demo_result=True,
            ),
            "/api/sign/demo": post_operation(
                "Run ephemeral ML-DSA signing and verification",
                {"algorithm": {"type": "string", "enum": list(DEMOS["sign"])}, "message": string},
                ["algorithm"], demo_result=True,
            ),
            "/api/schema/": {"get": {
                "summary": "Get the OpenAPI document",
                "responses": {"200": {"description": "OpenAPI document"}},
            }},
        },
    })
