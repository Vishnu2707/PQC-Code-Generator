"""Lab journey, downloads and completion credentials."""

from uuid import uuid4

from django.conf import settings
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.html import escape
from django.views.decorators.http import require_GET, require_http_methods

from .lab_catalog import LABS, LAB_BY_SLUG, lab_zip
from .models import LabCompletion


def get_lab(slug):
    try:
        return LAB_BY_SLUG[slug]
    except KeyError as exc:
        raise Http404("Lab not found") from exc


def completions(request):
    learner = request.session.get("lab_learner")
    return LabCompletion.objects.filter(learner=learner) if learner else LabCompletion.objects.none()


@require_GET
def index(request):
    passed = set(completions(request).values_list("lab_slug", "lab_revision"))
    labs = [{**lab, "passed": (lab["slug"], lab["revision"]) in passed} for lab in LABS]
    return render(request, "labs_list.html", {"labs": labs})


@require_http_methods(["GET", "POST"])
def detail(request, slug):
    lab = get_lab(slug)
    slug = lab["slug"]
    revision = lab["revision"]
    result = None
    if request.method == "GET" and request.path != reverse("lab_detail", args=[slug]):
        return redirect("lab_detail", slug, permanent=True)
    if settings.LAB_CREDENTIALS_ENABLED and "lab_learner" not in request.session:
        request.session["lab_learner"] = str(uuid4())
    if request.method == "POST":
        if not settings.LAB_CREDENTIALS_ENABLED:
            result = "Completion records are unavailable on this deployment."
        elif all(
            request.POST.get(f"answer{index}") == str(question["correct"])
            for index, question in enumerate(lab["quiz"], start=1)
        ):
            learner = request.session["lab_learner"]
            award, _ = LabCompletion.objects.get_or_create(
                learner=learner, lab_slug=slug, lab_revision=revision,
                defaults={"lab_title": lab["title"]},
            )
            return redirect("lab_certificate", award.pk)
        else:
            result = "Review the expected outputs and try the quiz again."
    award = completions(request).filter(lab_slug=slug, lab_revision=revision).first()
    return render(request, "lab_detail.html", {
        "lab": lab,
        "award": award,
        "result": result,
        "credentials_enabled": settings.LAB_CREDENTIALS_ENABLED,
    })


@require_GET
def download(request, slug):
    lab = get_lab(slug)
    return HttpResponse(lab_zip(lab), content_type="application/zip", headers={
        "Content-Disposition": f'attachment; filename="{lab["pack"]}.zip"',
    })


@require_GET
def certificate(request, credential):
    award = get_object_or_404(LabCompletion, pk=credential)
    return render(request, "lab_certificate.html", {
        "award": award,
        "verify_url": request.build_absolute_uri(reverse("lab_certificate", args=[award.pk])),
    })


@require_GET
def badge(request, credential):
    award = get_object_or_404(LabCompletion, pk=credential)
    lab_url = request.build_absolute_uri(reverse("lab_certificate", args=[award.pk]))
    title = escape(award.lab_title)
    lab_name = escape(award.lab_slug.replace("-", " "))
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 240" role="img">
<title>{title} completion badge</title>
<a href="{escape(lab_url)}">
<path d="M12 12H348V181H232L180 226L128 181H12Z" fill="#ffcb77" stroke="#111827" stroke-width="8"/>
<path d="M24 24H336V169H224L180 207L136 169H24Z" fill="#fff2cc" stroke="#7d5ba6" stroke-width="4"/>
<g font-family="monospace" text-anchor="middle" fill="#111827">
<text x="180" y="58" font-size="25" font-weight="bold">PQC ARCADE</text>
<text x="180" y="91" font-size="19">LAB COMPLETION</text>
<text x="180" y="124" font-size="10">{lab_name}</text>
<text x="180" y="151" font-size="10">{award.pk}</text>
</g></a></svg>"""
    return HttpResponse(svg, content_type="image/svg+xml", headers={
        "Content-Disposition": f'attachment; filename="{award.lab_slug}-badge.svg"',
        "Content-Security-Policy": "default-src 'none'; sandbox",
    })
