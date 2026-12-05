from django.urls import path
from . import api, views

urlpatterns = [
    path("", views.home_view, name="home"),
    path("generator/", views.generator_view, name="generator"),
    path("docs/", views.docs_view, name="docs"),
    path("blog/", views.blog_list_view, name="blog"),
    path("developer/", views.developer_view, name="developer"),
    path("download-zip/", views.download_zip, name="download_zip"),
    path("htmx/generate/", views.htmx_generate, name="htmx_generate"),
    path("api/generate/", views.api_generate_code, name="api_generate_code"),
    path("api/algorithms/", api.algorithms, name="api_algorithms"),
    path("api/kem/demo", api.demo, {"kind": "kem"}, name="api_kem_demo"),
    path("api/sign/demo", api.demo, {"kind": "sign"}, name="api_sign_demo"),
    path("api/schema/", api.schema, name="api_schema"),
    path("api-playground/", views.api_playground_view, name="api_playground"),
    path("labs/", views.labs_list_view, name="labs_list"),
    path("labs/<slug:slug>/", views.lab_detail_view, name="lab_detail"),
]
