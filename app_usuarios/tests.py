from django.test import TestCase
from django.urls import reverse
from .views import validar_registro


class RegistroTest(TestCase):

    def test_contrasenas_no_coinciden(self):
        datos = {
            "username": "juan", "first_name": "Juan", "last_name": "", 
            "email": "juan@correo.com", "telefono": "123", "direccion": "", "barrio": ""
        }
        # llamamos directamente a nuestra funcion de validacion
        errores = validar_registro(datos, password="Clave123#", password2="OtraClave123#")
        self.assertIn("Las contraseñas no coinciden.", errores)

    def test_correo_invalido(self):
        datos = {
            "username": "juan", "first_name": "Juan", "last_name": "", 
            "email": "correo-sin-arroba.com", "telefono": "", "direccion": "", "barrio": ""
        }
        errores = validar_registro(datos, password="Clave123#", password2="Clave123#")
        self.assertIn("El correo electrónico no es válido.", errores)

    def test_perfil_requiere_login(self):
        # si intento entrar al perfil sin loguearme, me debe redirigir al login
        response = self.client.get(reverse("perfil"))
        self.assertRedirects(response, "/usuarios/login/?next=/usuarios/perfil/")

