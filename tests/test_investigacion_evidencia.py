"""Casos sintéticos: no usa documentos ni datos institucionales."""
import unittest

from investigacion_evidencia import clasificar, modelo_coincide

MODELO = "MODELO-TEST-100"


def evidencia(criterio, valor, unidad=None, tipo="ficha_adjunta",
              modelo=MODELO, **extra):
    return {"criterio": criterio, "estado": "dato", "valor": valor,
            "unidad": unidad, "tipo": tipo, "modelo": modelo,
            "archivo": "ficha_sintetica.pdf",
            "url": ("https://example.org/manual" if tipo not in
                    ("ficha_adjunta", "documentacion_proveedor") else None),
            "localizacion": "página 1", "fragmento": "dato de prueba",
            **extra}


class CasosInvestigacion(unittest.TestCase):
    def evaluar(self, campo, evidencias, politica=False, hoja="ImpresorasBN"):
        return clasificar(hoja, campo, MODELO, evidencias, politica)

    def test_cumple_demostrado(self):
        r = self.evaluar("J", [evidencia("ram_gb", 2, "GB")])
        self.assertEqual((r["estado_evidencia"], r["decision_excel"]),
                         ("Cumple", "Cumple"))

    def test_incumple_demostrado(self):
        r = self.evaluar("J", [evidencia("ram_gb", 0.5, "GB")])
        self.assertEqual((r["estado_evidencia"], r["decision_excel"]),
                         ("No cumple", "No cumple"))

    def test_pdf_incompleto_manual_web_oficial(self):
        r = self.evaluar("J", [evidencia("ram_gb", 2, "GB",
                                       tipo="manual_oficial")])
        self.assertEqual(r["estado_evidencia"], "Cumple")
        self.assertEqual(r["detalle"][0]["fuentes"][0]["tipo"], "manual_oficial")

    def test_fuentes_contradictorias(self):
        r = self.evaluar("J", [evidencia("ram_gb", 2, "GB"),
                               evidencia("ram_gb", 0.5, "GB",
                                         tipo="manual_oficial")])
        self.assertEqual(r["estado_evidencia"], "Revisión manual")
        self.assertIsNone(r["decision_excel"])

    def test_no_encontrado(self):
        r = self.evaluar("J", [])
        self.assertEqual(r["estado_evidencia"], "No acreditado")
        self.assertIsNone(r["decision_excel"])
        r2 = self.evaluar("J", [], politica=True)
        self.assertEqual(r2["decision_excel"], "No cumple")
        self.assertEqual(r2["estado_evidencia"], "No acreditado")

    def test_modelo_equivocado(self):
        r = self.evaluar("J", [evidencia("ram_gb", 2, "GB",
                                        modelo="MODELO-TEST-101")])
        self.assertEqual(r["estado_evidencia"], "No acreditado")
        self.assertTrue(r["detalle"][0]["descartes"])
        self.assertFalse(modelo_coincide(MODELO, "MODELO-TEST-100A"))

    def test_opcional_no_incluido(self):
        r = self.evaluar("J", [evidencia("ram_gb", 2, "GB",
                                        opcional=True, incluido=False)])
        self.assertEqual(r["estado_evidencia"], "No acreditado")
        self.assertIsNone(r["decision_excel"])

    def test_opcional_incluido_acreditado(self):
        r = self.evaluar("J", [evidencia("ram_gb", 2, "GB",
                                        opcional=True, incluido=True)])
        self.assertEqual(r["estado_evidencia"], "Cumple")

    def test_conversion_unidades(self):
        r = self.evaluar("V", [evidencia("maximo_w", 1.5, "kW")])
        self.assertEqual(r["estado_evidencia"], "Cumple")

    def test_todas_las_condiciones_obligatorias(self):
        r = self.evaluar("H", [evidencia("pulgadas", 7, "pulgadas")])
        self.assertEqual(r["estado_evidencia"], "No acreditado")


if __name__ == "__main__":
    unittest.main()
