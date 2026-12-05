from django.contrib import admin
from .models import Categoria, Producto, Servicio

@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ("nombre", "descripcion")

@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ("nombre", "precio", "stock", "categoria", "disponible")
    list_filter = ("categoria", "disponible")

@admin.register(Servicio)
class ServicioAdmin(admin.ModelAdmin):
    list_display = ("nombre", "tipo", "precio", "activo")
    list_filter = ("tipo", "activo")



    