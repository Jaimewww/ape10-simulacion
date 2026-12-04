"""Pruebas de la presentación en consola."""

import unittest

import pandas as pd

from simulacion.consola import formatear_tabla

COLUMNAS = [
    "Distribución", "Media teórica", "Media experimental", "Varianza teórica", "Varianza experimental",
    "Desviación estándar teórica", "Desviación estándar experimental",
    "Tasa de aceptación teórica", "Tasa de aceptación experimental",
]


def _tabla():
    filas = [
        ("Uniforme(0, 1)", 0.5, 0.495945, 1 / 12, 0.081984, 0.288675, 0.286328, "no aplica", "no aplica"),
        ("Beta(2, 3)", 0.4, 0.398092, 0.04, 0.039131, 0.2, 0.197815, 0.5, 0.494707),
    ]
    return pd.DataFrame(filas, columns=COLUMNAS)


class TestFormatearTabla(unittest.TestCase):
    def test_incluye_cada_distribucion_con_medidas_alineadas(self):
        texto = formatear_tabla(_tabla())
        self.assertIn("Uniforme(0, 1)", texto)
        self.assertIn("0.5000 /   0.4959", texto)
        self.assertIn("0.0400 /   0.0391", texto)

    def test_las_tasas_solo_listan_aceptacion_rechazo(self):
        texto = formatear_tabla(_tabla())
        bloque = texto.split("Tasas de aceptación")[1]
        self.assertIn("Beta(2, 3)", bloque)
        self.assertIn("50.00%", bloque)
        self.assertIn("49.47%", bloque)
        self.assertNotIn("Uniforme", bloque)
        self.assertNotIn("no aplica", texto)

    def test_no_deja_espacios_al_final_de_las_lineas(self):
        for linea in formatear_tabla(_tabla()).splitlines():
            self.assertEqual(linea, linea.rstrip())


if __name__ == "__main__":
    unittest.main()
