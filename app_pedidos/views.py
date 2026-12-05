from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db import transaction
from django.contrib.auth.decorators import login_required
from app_catalogo.models import Producto
from app_usuarios.models import Perfil
from .models import Pedido, DetallePedido  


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


@login_required
def confirmar_pedido(request):
    carrito = obtener_carrito(request)
    if not carrito:
        messages.warning(request, "Tu carrito está vacío.")
        return redirect("ver_carrito")

    # Calcular total y verificar stock antes de mostrar/guardar
    items_a_comprar = []
    total = 0
    error_stock = False

    for producto_id, cantidad in carrito.items():
        try:
            producto = Producto.objects.get(id=producto_id)
            if producto.stock < cantidad:
                messages.error(request, f"No hay suficiente stock de {producto.nombre}. Solo quedan {producto.stock}.")
                error_stock = True
            else:
                subtotal = producto.precio * cantidad
                total += subtotal
                items_a_comprar.append((producto, cantidad, subtotal))
        except Producto.DoesNotExist:
            # Si el producto fue borrado de la base de datos
            messages.error(request, "Uno de los productos ya no existe.")
            return redirect("ver_carrito")

    if error_stock:
        return redirect("ver_carrito")

    perfil_cliente, _ = Perfil.objects.get_or_create(usuario=request.user)
    errores = []

    if request.method == "POST":
        direccion = request.POST.get("direccion_entrega", "").strip()
        metodo_pago = request.POST.get("metodo_pago", "CONTRAENTREGA")
        notas = request.POST.get("notas", "").strip()

        if not direccion:
            errores.append("La dirección de entrega es obligatoria.")
        
        if not errores:
            # transaction.atomic asegura que si falla un guardado, no se guarde nada
            with transaction.atomic():
                pedido = Pedido.objects.create(
                    cliente=request.user,
                    total=total,
                    direccion_entrega=direccion,
                    metodo_pago=metodo_pago,
                    notas=notas,
                )

                for producto, cantidad, subtotal in items_a_comprar:
                    # Guardamos la "foto" del producto en el detalle
                    DetallePedido.objects.create(
                        pedido=pedido,
                        producto=producto,
                        nombre_producto=producto.nombre,
                        precio_unitario=producto.precio,
                        cantidad=cantidad,
                    )
                    # Descontamos el stock
                    producto.stock -= cantidad
                    producto.save()

#vaciar el carrito
            request.session["carrito"] = {}
            request.session.modified = True
            
            messages.success(request, f"¡Pedido #{pedido.id} confirmado con éxito!")
            return redirect("detalle_pedido", pedido_id=pedido.id)

    return render(request, "app_pedidos/confirmar_pedido.html", {
        "items": items_a_comprar,
        "total": total,
        "perfil": perfil_cliente,
        "errores": errores,
    })


@login_required
def mis_pedidos(request):
    pedidos = Pedido.objects.filter(cliente=request.user)
    return render(request, "app_pedidos/mis_pedidos.html", {"pedidos": pedidos})


@login_required
def detalle_pedido(request, pedido_id):
    # get_object_or_404 con cliente=request.user evita que un usuario vea pedidos de otros
    pedido = get_object_or_404(Pedido, id=pedido_id, cliente=request.user)
    return render(request, "app_pedidos/detalle_pedido.html", {"pedido": pedido})



