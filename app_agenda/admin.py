from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import Cita


@admin.action(description="Confirmar citas seleccionadas")
def confirmar_citas(modeladmin, request, queryset):
    queryset.update(estado="CONFIRMADA")


@admin.register(Cita)
class CitaAdmin(ModelAdmin):
    list_display = ("fecha_hora", "mascota", "servicio", "cliente", "estado")
    list_filter = ("estado", "servicio")
    date_hierarchy = "fecha_hora"
    actions = [confirmar_citas]


    