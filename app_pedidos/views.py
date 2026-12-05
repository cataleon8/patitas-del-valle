from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from app_catalogo.models import Producto


def obtener_carrito(request):
    """Devuelve el carrito de la sesión o lo crea vacío si no existe."""
    return request.session.get("carrito", {})


def guardar_carrito(request, carrito):
    """Guarda el diccionario del carrito en la sesión."""
    request.session["carrito"] = carrito
    request.session.modified = True # le dice a Django que guarde el cambio



def ver_carrito(request):
    carrito = obtener_carrito(request)
    items = []
    total = 0

    for producto_id, cantidad in carrito.items():
        producto = get_object_or_404(Producto, id=producto_id)
        subtotal = producto.precio * cantidad
        total += subtotal
        items.append({
            "producto": producto,
            "cantidad": cantidad,
            "subtotal": subtotal,
        })

    return render(request, "app_pedidos/carrito.html", {"items": items, "total": total})


def agregar_al_carrito(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id)
    carrito = obtener_carrito(request)
    
    # las llaves de la sesion siempre son texto (string)
    producto_id_str = str(producto.id)
    
    # ssi ya esta en el carrito, suma 1. si no lo crea con cantidad 1
    carrito[producto_id_str] = carrito.get(producto_id_str, 0) + 1
    guardar_carrito(request, carrito)
    
    messages.success(request, f"¡{producto.nombre} se agregó al carrito!")
    return redirect(request.META.get('HTTP_REFERER', 'lista_productos'))


def actualizar_carrito(request):
    if request.method == "POST":
        carrito = obtener_carrito(request)
        for producto_id, cantidad in request.POST.items():
            if producto_id.startswith("cantidad_"):
                id_real = producto_id.replace("cantidad_", "")
                try:
                    cantidad = int(cantidad)
                    if cantidad > 0:
                        carrito[id_real] = cantidad
                    else:
                        carrito.pop(id_real, None) #si es 0, lo borra del carrito
                except ValueError:
                    pass
        guardar_carrito(request, carrito)
        messages.info(request, "Carrito actualizado.")
    return redirect("ver_carrito")


def quitar_del_carrito(request, producto_id):
    carrito = obtener_carrito(request)
    carrito.pop(str(producto_id), None)
    guardar_carrito(request, carrito)
    messages.warning(request, "Producto eliminado del carrito.")
    return redirect("ver_carrito")


def vaciar_carrito(request):
    request.session["carrito"] = {}
    request.session.modified = True
    messages.warning(request, "Carrito vaciado.")
    return redirect("ver_carrito")


