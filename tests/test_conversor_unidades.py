import unittest
from conversor_unidades import convertir

class TestConversor(unittest.TestCase):

    def test_unidad_desconocida(self):
        with self.assertRaises(ValueError):
            convertir(10, "xyz", "xyz")

	
    def test_magnitudes_incompatibles(self):
        with self.assertRaises(ValueError):
            convertir(100, "W", "GB")

    def test_numero_negativo(self):
        with self.assertRaises(ValueError):
            convertir(-2, "kW", "W")

    def test_alias(self):
        self.assertAlmostEqual(convertir(10, "inches", "mm"), 254)

    def test_unidades_binarias(self):
        self.assertEqual(convertir(1024, "MiB", "GiB"), 1)

    def test_resolucion(self):
        self.assertEqual(convertir(600, "ppp", "dpi"), 600)

    def test_velocidad_incompatible(self):
        with self.assertRaises(ValueError):
            convertir(30, "ipm", "ppm")

    def test_bits_bytes(self):
        self.assertEqual(convertir(8, "Mb", "MB"), 1)

    def test_mb_gb(self):
        self.assertEqual(convertir(2000, "MB", "GB"), 2)


    def test_frecuencia(self):
        self.assertAlmostEqual(convertir(600, "MHz", "GHz"), 0.6)

    def test_garantia(self):
        self.assertEqual(convertir(1, "años", "meses"), 12)

    def test_potencia(self):
        self.assertEqual(convertir(2, "kW", "W"), 2000)

    def test_capacidad_bandeja(self):
        self.assertEqual(convertir(250, "hojas", "hojas"), 250)

    def test_velocidad_impresion(self):
        self.assertEqual(convertir(40, "ppm", "ppm"), 40)


    def test_desbordamiento(self):
        with self.assertRaises(ValueError):
            convertir(1e308, "kW", "W")

    def test_entero_extremo(self):
        with self.assertRaises(ValueError):
            convertir(10**400, "W", "kW")

    def test_infinito(self):
        with self.assertRaises(ValueError):
            convertir(float("inf"), "W", "kW")

    def test_nan(self):
        with self.assertRaises(ValueError):
            convertir(float("nan"), "W", "kW")

    def test_booleano(self):
        with self.assertRaises(ValueError):
            convertir(True, "W", "kW")

    def test_espacios(self):
        self.assertEqual(convertir(8, " Mb ", " MB "), 1)


if __name__=="__main__":
	unittest.main()