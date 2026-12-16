from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from app_catalogo.models import Servicio
from app_usuarios.models import Mascota
from .models import Cita


class AgendarCitaTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username="cliente", password="Clave123#")
        self.mascota = Mascota.objects.create(propietario=self.user, nombre="Firulais")
        self.servicio = Servicio.objects.create(nombre="Baño", tipo="PELUQUERIA", precio=30000)
        self.client.login(username="cliente", password="Clave123#")
        self.url = reverse("agendar", args=[self.servicio.id])

    def test_formulario_incluye_fecha_minima_actual(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200) ## aassert equal es para verificar que la respuesta sea 200
        self.assertRegex( # el assertregex sirve para verificar q una cadena cumple con el formato o patron
            response.content.decode(),
            r'type="datetime-local"[^>]*min="\d{4}-\d{2}-\d{2}T\d{2}:\d{2}"',
        )

    def test_no_permite_agendar_fecha_pasada(self):
        fecha_pasada = (timezone.localtime() - timedelta(days=1)).strftime("%Y-%m-%dT%H:%M")
        response = self.client.post(self.url, {
            "mascota_id": self.mascota.id,
            "fecha_hora": fecha_pasada,
            "observaciones": "",
        })
        self.assertEqual(response.status_code, 200) 
        self.assertContains(response, "La fecha y hora debe ser en el futuro.")
        self.assertEqual(Cita.objects.count(), 0)

    def test_agendar_fecha_futura_valida(self):
        fecha = timezone.localtime() + timedelta(days=1)
        while fecha.weekday() == 6:  # para evitar domingo
            fecha += timedelta(days=1)
        fecha = fecha.replace(hour=10, minute=0, second=0, microsecond=0)

        response = self.client.post(self.url, {
            "mascota_id": self.mascota.id,
            "fecha_hora": fecha.strftime("%Y-%m-%dT%H:%M"),
            "observaciones": "Primera visita",
        })
        self.assertRedirects(response, reverse("mis_citas"))
        self.assertEqual(Cita.objects.count(), 1)

        cita = Cita.objects.get()
        self.assertIn(cita.id, self.client.session["servicios_carrito"])
