from django.urls import path
from . import views

urlpatterns = [
    path("", views.home_view, name="home"),
    path("generator/", views.generator_view, name="generator"),
    path("docs/", views.docs_view, name="docs"),
    path("blog/", views.blog_list_view, name="blog"),
    path("developer/", views.developer_view, name="developer"),
]
