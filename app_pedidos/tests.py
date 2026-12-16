from datetime import timedelta

from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone
from app_agenda.models import Cita
from app_catalogo.models import Categoria, Producto, Servicio
from app_usuarios.models import Mascota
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


class ServiciosEnCarritoTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username="cliente2", password="Clave123#")
        self.mascota = Mascota.objects.create(propietario=self.user, nombre="Michi")
        self.servicio = Servicio.objects.create(nombre="Consulta veterinaria", tipo="VETERINARIA", precio=60000)
        self.client.login(username="cliente2", password="Clave123#")
        self.cita = Cita.objects.create(
            cliente=self.user,
            mascota=self.mascota,
            servicio=self.servicio,
            fecha_hora=timezone.localtime() + timedelta(days=1),
        )

    def test_ver_carrito_muestra_servicio_agendado(self):
        session = self.client.session
        session["servicios_carrito"] = [self.cita.id]
        session.save()

        response = self.client.get(reverse("ver_carrito"))
        self.assertContains(response, self.servicio.nombre)
        self.assertContains(response, self.mascota.nombre)
        self.assertContains(response, "60000")  # el total incluye el servicio

    def test_quitar_servicio_del_carrito_cancela_cita(self):
        session = self.client.session
        session["servicios_carrito"] = [self.cita.id]
        session.save()

        response = self.client.get(reverse("quitar_servicio_carrito", args=[self.cita.id]))
        self.assertRedirects(response, reverse("ver_carrito"))
        self.assertEqual(self.client.session["servicios_carrito"], [])
        self.cita.refresh_from_db()
        self.assertEqual(self.cita.estado, "CANCELADA")

    def test_confirmar_pedido_solo_con_servicio(self):
        session = self.client.session
        session["servicios_carrito"] = [self.cita.id]
        session.save()

        response = self.client.post(reverse("confirmar_pedido"), {
            "direccion_entrega": "",
            "metodo_pago": "CONTRAENTREGA",
            "notas": "",
        })

        pedido = Pedido.objects.get()
        self.assertRedirects(response, reverse("detalle_pedido", args=[pedido.id]))
        self.assertEqual(pedido.total, self.servicio.precio)

        detalle = pedido.detalles.get()
        self.assertEqual(detalle.servicio, self.servicio)
        self.assertEqual(detalle.cita, self.cita)
        self.assertIsNone(detalle.producto)
        self.assertEqual(self.client.session["servicios_carrito"], [])

    def test_confirmar_pedido_con_producto_y_servicio(self):
        categoria = Categoria.objects.create(nombre="Alimento")
        producto = Producto.objects.create(nombre="Croquetas", categoria=categoria, precio=40000, stock=5)
        session = self.client.session
        session["carrito"] = {str(producto.id): 2}
        session["servicios_carrito"] = [self.cita.id]
        session.save()

        response = self.client.post(reverse("confirmar_pedido"), {
            "direccion_entrega": "Calle 10 #5-20",
            "metodo_pago": "TRANSFERENCIA",
            "notas": "",
        })

        pedido = Pedido.objects.get()
        self.assertRedirects(response, reverse("detalle_pedido", args=[pedido.id]))
        self.assertEqual(pedido.total, 40000 * 2 + 60000)
        self.assertEqual(pedido.detalles.count(), 2)
        self.assertEqual(pedido.detalles.get(producto=producto).cantidad, 2)
        self.assertEqual(pedido.detalles.get(servicio=self.servicio).cita, self.cita)

        producto.refresh_from_db()
        self.assertEqual(producto.stock, 3)
        self.assertEqual(self.client.session["carrito"], {})
        self.assertEqual(self.client.session["servicios_carrito"], [])

