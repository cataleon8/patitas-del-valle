from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from app_catalogo.models import Categoria, Producto
from .models import Pedido, DetallePedido


class CarritoTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username="testuser", password="ClaveSegura#2026")
        cat = Categoria.objects.create(nombre="Alimento")
        self.producto = Producto.objects.create(nombre="Croquetas", categoria=cat, precio=50000, stock=5)

    def test_agregar_al_carrito_guarda_en_sesion(self):
        # simulamos un GET a la vista de agregar al carrito
        url = reverse("agregar_al_carrito", args=[self.producto.id])
        self.client.get(url)
        
        # Revisamos la sesión
        session = self.client.session
        carrito = session.get("carrito", {})
        self.assertEqual(carrito[str(self.producto.id)], 1)

    def test_ver_carrito_calcula_total(self):
        # metemos el producto a la sesion directa
        session = self.client.session
        session["carrito"] = {str(self.producto.id): 2}
        session.save()

        response = self.client.get(reverse("ver_carrito"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "100000") # 50000 * 2 = 100000


class PedidoTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username="cliente", password="Clave123#")
        cat = Categoria.objects.create(nombre="Juguetes")
        self.producto = Producto.objects.create(nombre="Hueso", categoria=cat, precio=20000, stock=10)

    def test_subtotal_detalle_pedido(self):
        # verifica la propiedad @property del modelo detallePedido
        pedido = Pedido.objects.create(cliente=self.user, total=40000, direccion_entrega="Calle 1")
        detalle = DetallePedido.objects.create(
            pedido=pedido,
            producto=self.producto,
            nombre_producto="Hueso",
            precio_unitario=20000,
            cantidad=2
        )
        # el subtotal debería ser 40.000
        self.assertEqual(detalle.subtotal, 40000)

