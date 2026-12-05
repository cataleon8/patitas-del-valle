from django.contrib import admin
from unfold.admin import ModelAdmin, TabularInline
from .models import Pedido, DetallePedido


class DetallePedidoInline(TabularInline):  # Nota el cambio a TabularInline de Unfold
    model = DetallePedido
    extra = 0
    readonly_fields = ("nombre_producto", "precio_unitario", "cantidad")


@admin.action(description="Marcar pedidos seleccionados como ENVIADOS")
def marcar_enviado(modeladmin, request, queryset):
    queryset.update(estado="ENVIADO")


@admin.register(Pedido)
class PedidoAdmin(ModelAdmin):
    list_display = ("id", "cliente", "total", "estado", "creado_en")
    list_filter = ("estado", "metodo_pago")
    search_fields = ("id", "cliente__username")
    inlines = [DetallePedidoInline]
    actions = [marcar_enviado]


    