"""Pruebas de integración JSON sintéticas; no acceden a Excel ni a Internet."""
import unittest

from reporte_integral import generar
from buscar_especificaciones import candidatos_rss, host_permitido, modelo_exacto_en_texto


def pendiente(id_, tipo, letra):
    return {"id": id_, "tipo": tipo, "hoja": "ImpresorasBN",
            "celda": letra + "2", "requisito": "Requisito de ensayo",
            "identidad_original": ["1", "EMPRESA PRUEBA", "RUT PRUEBA",
                                  "MARCA PRUEBA", "MODELO PRUEBA"]}


class InformeIntegral(unittest.TestCase):
    def test_todas_las_celdas_tienen_estado_y_justificacion(self):
        casos = [pendiente("ImpresorasBN!J2", "tecnico", "J"),
                 pendiente("ImpresorasBN!C2", "rut", "C")]
        informe = generar(casos)
        self.assertEqual(len(informe), 2)
        self.assertTrue(all(x["estado_evidencia"] and x["justificacion"] for x in informe))
        self.assertTrue(all(x["decision_excel"] is None for x in informe))

    def test_rechaza_ids_no_pendientes(self):
        with self.assertRaises(ValueError):
            generar([pendiente("ImpresorasBN!J2", "tecnico", "J")],
                    {"ImpresorasBN!J3": []})

    def test_no_duplica_celdas(self):
        p = pendiente("ImpresorasBN!J2", "tecnico", "J")
        with self.assertRaises(ValueError):
            generar([p, p])


class BusquedaPublica(unittest.TestCase):
    def test_filtra_dominio_y_https(self):
        self.assertTrue(host_permitido("https://support.canon.com/manual", "canon.com"))
        self.assertFalse(host_permitido("https://canon.com.ejemplo.org/manual", "canon.com"))
        self.assertFalse(host_permitido("http://canon.com/manual", "canon.com"))

    def test_identidad_modelo_completa(self):
        self.assertTrue(modelo_exacto_en_texto("ABC-123", "Manual ABC-123."))
        self.assertFalse(modelo_exacto_en_texto("ABC-123", "Manual ABC-123X."))

    def test_rss_descarta_otros_sitios(self):
        xml = b"""<rss><channel>
          <item><link>https://canon.com/a</link><title>Prueba</title></item>
          <item><link>https://example.org/b</link><title>Otro</title></item>
        </channel></rss>"""
        encontrados = candidatos_rss(xml, "canon.com")
        self.assertEqual(len(encontrados), 1)
        self.assertEqual(encontrados[0]["url"], "https://canon.com/a")


if __name__ == "__main__":
    unittest.main()
