from django.shortcuts import render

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