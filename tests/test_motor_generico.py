
import unittest
from motor_generico import evaluar_requisito


class TestMotorGenerico(unittest.TestCase):

    def test_impresora(self):
        requisito = {
            "operador": "min",
            "valor": 1,
            "unidad": "GB"
        }
        hecho = {"valor": 2000, "unidad": "MB"}

        self.assertEqual(
            evaluar_requisito(requisito, hecho),
            "cumple"
        )

    def test_computador(self):
        requisito = {
            "operador": "min",
            "valor": 16,
            "unidad": "GB"
        }
        hecho = {"valor": 8, "unidad": "GB"}

        self.assertEqual(
            evaluar_requisito(requisito, hecho),
            "incumple"
        )

    def test_celular(self):
        requisito = {
            "operador": "min",
            "valor": 128,
            "unidad": "GB"
        }
        hecho = {"valor": 256, "unidad": "GB"}

        self.assertEqual(
            evaluar_requisito(requisito, hecho),
            "cumple"
        )

    def test_caracteristicas_diferentes(self):
        requisito = {
            "caracteristica": "ram",
            "operador": "min",
            "valor": 16,
            "unidad": "GB"
        }

        hecho = {
            "caracteristica": "almacenamiento",
            "valor": 512,
            "unidad": "GB"
        }

        with self.assertRaises(ValueError):
            evaluar_requisito(requisito, hecho)
