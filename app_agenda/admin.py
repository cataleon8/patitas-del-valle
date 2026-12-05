from django.contrib import admin
from .models import Cita

@admin.register(Cita)
class CitaAdmin(admin.ModelAdmin):
    list_display = ("fecha_hora", "mascota", "servicio", "cliente", "estado")
    list_filter = ("estado", "servicio")
    date_hierarchy = "fecha_hora"

