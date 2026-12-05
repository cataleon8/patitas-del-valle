from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q
from django.contrib import messages

from .models import Categoria, Producto, Servicio
from app_usuarios.permisos import solo_administradores


def lista_productos(request):
    productos = Producto.objects.filter(disponible=True)
    categorias = Categoria.objects.all()
    
    # bbtener parametros de busqueda y filtro
    busqueda = request.GET.get("q", "").strip()
    categoria_id = request.GET.get("categoria", "")

    # Búsqueda por nombre o descripción
    if busqueda:
        productos = productos.filter(
            Q(nombre__icontains=busqueda) | Q(descripcion__icontains=busqueda)
        )

    # filltro por categoría
    if categoria_id:
        productos = productos.filter(categoria_id=categoria_id)

    return render(request, "app_catalogo/lista_productos.html", {
        "productos": productos,
        "categorias": categorias,
        "busqueda": busqueda,
        "categoria_actual": categoria_id,
    })


def detalle_producto(request, id):
    # get_object_or_404 busca el producto por id, si no existe lanza error 404
    producto = get_object_or_404(Producto, id=id)
    return render(request, "app_catalogo/detalle_producto.html", {"producto": producto})


def lista_servicios(request):
    servicios = Servicio.objects.filter(activo=True)
    return render(request, "app_catalogo/lista_servicios.html", {"servicios": servicios})


@solo_administradores
def inicializar(request):
    """Carga datos de ejemplo en la base de datos (solo admin)."""
    # categorías
    cat_alimento, _ = Categoria.objects.get_or_create(nombre="Alimento")
    cat_juguetes, _ = Categoria.objects.get_or_create(nombre="Juguetes")
    cat_higiene, _ = Categoria.objects.get_or_create(nombre="Higiene")

    # productos
    Producto.objects.get_or_create(nombre="Concentrado Adulto 10kg", categoria=cat_alimento, precio=135000, stock=20, descripcion="Alimento balanceado para perros adultos.")
    Producto.objects.get_or_create(nombre="Concentrado Gato 3kg", categoria=cat_alimento, precio=85000, stock=15, descripcion="Alimento premium para gatos.")
    Producto.objects.get_or_create(nombre="Pelota de caucho", categoria=cat_juguetes, precio=15000, stock=50, descripcion="Juguete resistente para perros.")
    Producto.objects.get_or_create(nombre="Shampoo antipulgas", categoria=cat_higiene, precio=28000, stock=10, descripcion="Shampoo con fórmula suave para mascotas.")

    # Crear servicios
    Servicio.objects.get_or_create(nombre="Baño y peluquería", tipo="PELUQUERIA", precio=45000, duracion_minutos=60, descripcion="Baño completo, corte y secado.")
    Servicio.objects.get_or_create(nombre="Consulta veterinaria", tipo="VETERINARIA", precio=60000, duracion_minutos=30, descripcion="Revisión general y vacunación.")
    Servicio.objects.get_or_create(nombre="Paseo de 1 hora", tipo="PASEO", precio=20000, duracion_minutos=60, descripcion="Paseo guiado por un profesional.")

    messages.success(request, "Datos de ejemplo cargados correctamente.")
    return redirect("lista_productos")

