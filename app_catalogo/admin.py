from django.contrib import admin
from django.utils.html import format_html
from unfold.admin import ModelAdmin
from .models import Categoria, Producto, Servicio


@admin.register(Categoria)
class CategoriaAdmin(ModelAdmin):
    list_display = ("nombre", "descripcion")


@admin.register(Producto)
class ProductoAdmin(ModelAdmin):
    list_display = ("nombre", "precio", "stock", "categoria", "alerta_stock")
    list_filter = ("categoria", "disponible")
    search_fields = ("nombre",)

    def alerta_stock(self, obj):
        if obj.stock <= 5:
            return format_html('<span style="color: red; font-weight: bold;">⚠ Bajo stock ({})</span>', obj.stock)
        return format_html('<span style="color: green;">OK ({})</span>', obj.stock)
    
    alerta_stock.short_description = "Alerta de Stock"


@admin.register(Servicio)
class ServicioAdmin(ModelAdmin):
    list_display = ("nombre", "tipo", "precio", "activo")
    list_filter = ("tipo", "activo")

