import tempfile
import unittest
from pathlib import Path

from cambios import comparar


class Pruebas(unittest.TestCase):
    def setUp(self):
        carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        self.a = Path(carpeta.name) / "a.csv"
        self.b = Path(carpeta.name) / "b.csv"
        self.a.write_text('id,nota\n01,"azul, rey"\n02,verde\n', encoding="utf-8-sig")

    def test_orden_y_separador_no_importan(self):
        self.b.write_text("nota;id\nverde;02\nazul, rey;01\n", encoding="utf8")
        self.assertFalse(any(comparar(self.a, self.b, "id").values()))

    def test_identificadores_con_ceros(self):
        self.b.write_text("id,nota\n02,gris\n1,blanco\n", encoding="utf8")
        self.assertEqual(comparar(self.a, self.b, "id"), {
            "altas": ["1"], "bajas": ["01"], "cambios": {"02": {"nota": ["verde", "gris"]}}
        })

    def test_no_pierde_filas_en_silencio(self):
        for datos in ["id,nota\n1,a\n1,b", "id,nota\n,a", "id,nota\n1,a,b",
                      "id,nota,nota", "id,otra", "clave,nota", ""]:
            with self.subTest(datos=datos):
                self.b.write_text(datos, encoding="utf8")
                with self.assertRaises(ValueError):
                    comparar(self.a, self.b, "id")
