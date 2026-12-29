
import unittest
from motor_generico import evaluar_requisito, evaluar_con_evidencia


class TestMotorGenerico(unittest.TestCase):

   

    def test_computador(self):
        requisito = {
            "caracteristica": "ram",
            "operador": "min",
            "valor": 16,
            "unidad": "GB"
        }
        hecho = {"caracteristica": "ram", "valor": 8, "unidad": "GB"}

        self.assertEqual(
            evaluar_requisito(requisito, hecho),
            "incumple"
        )

    def test_celular(self):
        requisito = {
            "caracteristica": "almacenamiento",
            "operador": "min",
            "valor": 128,
            "unidad": "GB"
        }
        hecho = {"caracteristica": "almacenamiento", "valor": 256, "unidad": "GB"}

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

        with self.assertRaisesRegex(ValueError, "Características diferentes"):
            evaluar_requisito(requisito, hecho)

    def test_impresora(self):
        requisito = {
            "caracteristica": "ram",
            "operador": "min",
            "valor": 1,
            "unidad": "GB"
        }

        hecho = {
            "caracteristica": "ram",
            "valor": 2000,
            "unidad": "MB"
        }

        self.assertEqual(
            evaluar_requisito(requisito, hecho),
            "cumple"
        )

    def test_requisito_negativo(self):
        requisito = {
            "caracteristica": "ram",
            "operador": "min",
            "valor": -16,
            "unidad": "GB"
        }

        hecho = {
            "caracteristica": "ram",
            "valor": 8,
            "unidad": "GB"
        }

        with self.assertRaisesRegex(ValueError, "negativo"):
            evaluar_requisito(requisito, hecho)

    def test_operador_invalido(self):
        requisito = {
            "caracteristica": "ram",
            "operador": "mayor",
            "valor": 16,
            "unidad": "GB"
        }

        hecho = {
            "caracteristica": "ram",
            "valor": 32,
            "unidad": "GB"
        }

        with self.assertRaisesRegex(ValueError, "Operador inválido"):
            evaluar_requisito(requisito, hecho)

    def test_unidad_desconocida(self):
        requisito = {
            "caracteristica": "ram",
            "operador": "min",
            "valor": 16,
            "unidad": "XYZ"
        }

        hecho = {
            "caracteristica": "ram",
            "valor": 32,
            "unidad": "GB"
        }

        with self.assertRaisesRegex(ValueError, "Unidad desconocida"):
            evaluar_requisito(requisito, hecho)

    def test_caracteristica_vacia(self):
        requisito = {
            "caracteristica": "",
            "operador": "min",
            "valor": 16,
            "unidad": "GB"
        }

        hecho = {
            "caracteristica": "ram",
            "valor": 32,
            "unidad": "GB"
        }

        with self.assertRaisesRegex(ValueError, "Característica inválida"):
            evaluar_requisito(requisito, hecho)

    def test_booleano_cumple(self):
        requisito = {
            "caracteristica": "wifi",
            "operador": "igual",
            "valor": True
        }

        hecho = {
            "caracteristica": "wifi",
            "valor": True
        }

        self.assertEqual(
            evaluar_requisito(requisito, hecho),
            "cumple"
        )

    def test_booleano_incumple(self):
        requisito = {
            "caracteristica": "wifi",
            "operador": "igual",
            "valor": True
        }

        hecho = {
            "caracteristica": "wifi",
            "valor": False
        }

        self.assertEqual(
            evaluar_requisito(requisito, hecho),
            "incumple"
        )

    def test_booleano_operador_invalido(self):
        requisito = {
            "caracteristica": "wifi",
            "operador": "min",
            "valor": True
        }

        hecho = {
            "caracteristica": "wifi",
            "valor": True
        }

        with self.assertRaisesRegex(ValueError, "Operador booleano inválido"):
            evaluar_requisito(requisito, hecho)

    def test_booleano_unidad_invalida(self):
        requisito = {
            "caracteristica": "wifi",
            "operador": "igual",
            "valor": True,
            "unidad": "GB"
        }

        hecho = {
            "caracteristica": "wifi",
            "valor": True
        }

        with self.assertRaisesRegex(ValueError, "Un booleano no requiere unidad"):
            evaluar_requisito(requisito, hecho)

    def test_evidencia_completa(self):
        requisito = {
            "caracteristica": "ram",
            "operador": "min",
            "valor": 8,
            "unidad": "GB"
        }

        hecho = {
            "caracteristica": "ram",
            "valor": 16,
            "unidad": "GB",
            "evidencia": {
                "archivo": "ficha_tecnica.pdf",
                "pagina": "3",
                "fragmento": "Memoria RAM: 16 GB",
                "justificacion": "Memoria instalada"
            }
        }

        resultado = evaluar_con_evidencia(requisito, hecho)

        self.assertEqual(resultado["resultado"], "cumple")

        self.assertEqual(resultado["caracteristica"], "ram")

        self.assertEqual(resultado["evidencia"], hecho["evidencia"])

    def test_evidencia_incompleta(self):
        requisito = {
            "caracteristica": "ram",
            "operador": "min",
            "valor": 8,
            "unidad": "GB"
        }

        hecho = {
            "caracteristica": "ram",
            "valor": 16,
            "unidad": "GB",
            "evidencia": {
                "archivo": "ficha_tecnica.pdf"
            }
        }

        with self.assertRaisesRegex(ValueError, "Evidencia incompleta"):
            evaluar_con_evidencia(requisito, hecho)
