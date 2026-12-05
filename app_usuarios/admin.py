from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import Perfil, Mascota


@admin.register(Perfil)
class PerfilAdmin(ModelAdmin):
    list_display = ("usuario", "telefono", "barrio")
    search_fields = ("usuario__username", "telefono")


@admin.register(Mascota)
class MascotaAdmin(ModelAdmin):
    list_display = ("nombre", "especie", "propietario", "edad_anios")
    list_filter = ("especie",)
    search_fields = ("nombre", "propietario__username")


    