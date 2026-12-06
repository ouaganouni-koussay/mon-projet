import django
from django.shortcuts import render


def accueil(request):
    return render(
        request,
        'catalog/accueil.html',
        {'django_version': django.get_version()},
    )
