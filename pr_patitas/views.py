from django.shortcuts import render

def inicio(request):
    return render(request, "inicio.html")

def error_404(request, exception):
    return render(request, "404.html", status=404)

def error_500(request):
    return render(request, "500.html", status=500)

    