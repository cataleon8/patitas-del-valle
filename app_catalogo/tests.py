from django.test import TestCase
from django.core.exceptions import ValidationError
from .models import Categoria, Producto


class ProductoModelTest(TestCase):
    
    def setUp(self):
        # setUp se ejecuta ANTES de cada prueba. Creamos datos falsos.
        self.categoria = Categoria.objects.create(nombre="Juguetes")
        self.producto = Producto.objects.create(
            nombre="Pelota",
            categoria=self.categoria,
            precio=15000,
            stock=10
        )

    def test_str_devuelve_el_nombre(self):
        # verifica que el __str__ del producto devuelva "Pelota"
        self.assertEqual(str(self.producto), "Pelota")

    def test_precio_negativo_lanza_error(self):
        # verifica que el validador MinValuevalidator funcione
        self.producto.precio = -5000
        with self.assertRaises(ValidationError):
            self.producto.full_clean() # full_clean  es para q ejecuta los validadores

    def test_relacion_categoria_producto(self):
        # Verifica que el producto esté en la categoría
        self.assertEqual(self.producto.categoria.nombre, "Juguetes")
        self.assertEqual(self.categoria.producto_set.count(), 1)


