

def carrito_context(request):
    """Inyecta la cantidad total de items en todas las plantillas."""
    carrito = request.session.get("carrito", {})
    cantidad_total = sum(carrito.values())
    return {"carrito_cantidad": cantidad_total}



