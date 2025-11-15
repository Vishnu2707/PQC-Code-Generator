from django.urls import path
from . import views
from core.views import download_zip
from core.views import htmx_generate
from core.views import api_generate_code
from core.views import api_playground_view

urlpatterns = [
    path("", views.home_view, name="home"),
    path("generator/", views.generator_view, name="generator"),
    path("docs/", views.docs_view, name="docs"),
    path("blog/", views.blog_list_view, name="blog"),
    path("developer/", views.developer_view, name="developer"),
    path("download-zip/", download_zip, name="download_zip"),
    path("htmx/generate/", views.htmx_generate, name="htmx_generate"),
    path("api/generate/", views.api_generate_code, name="api_generate_code"),
    path("api-playground/", views.api_playground_view, name="api_playground"),
]
