

def carrito_context(request):
    """Inyecta la cantidad total de items en todas las plantillas."""
    carrito = request.session.get("carrito", {})
    servicios = request.session.get("servicios_carrito", [])
    cantidad_total = sum(carrito.values()) + len(servicios)
    return {"carrito_cantidad": cantidad_total}


