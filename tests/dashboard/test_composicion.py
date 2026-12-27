"""Comprobaciones sintéticas de listas de bienes y denominaciones empresariales."""
import unittest
from pathlib import Path

try:
    import duckdb
    from jinja2 import Environment
except ImportError:
    duckdb = None


@unittest.skipIf(duckdb is None, "Requiere el entorno .venv-dbt")
class TestComposicion(unittest.TestCase):
    def test_listado_de_familias_y_kit(self):
        macro = Path(__file__).resolve().parents[2] / "dbt/macros/composicion_ti.sql"
        funciones = Environment().from_string(macro.read_text(encoding="utf-8")).module
        familias = funciones.familias_lista_ti('texto')
        kit = funciones.kit_teclado_mouse('texto')
        with duckdb.connect() as con:
            casos = [
                ('Insumos, según detalle:\n- 5 Power bank\n- 2 Micrófonos USB\n- 10 teclados', ['Micrófonos','Power banks','Teclados'], False),
                ('Especificaciones:\n- 8 GB RAM\n- 2 puertos USB\n- 15 pulgadas', [], False),
                ('Kit de teclado y mouse', [], True),
                ('- 3 Teclados negros\n- 4 Teclados blancos', ['Teclados'], False),
            ]
            for texto, esperado, es_kit in casos:
                with self.subTest(texto=texto):
                    obtenido = con.execute(f"WITH x AS (SELECT lower(strip_accents(?)) AS texto) SELECT {familias}, {kit} FROM x", [texto]).fetchone()
                    self.assertEqual(obtenido, (esperado, es_kit))

    def test_denominacion_empresarial(self):
        macro = Path(__file__).resolve().parents[2] / "dbt/macros/nombre_empresa_ti.sql"
        funcion = Environment().from_string(macro.read_text(encoding="utf-8")).module.denominacion_empresa_ti('nombre')
        with duckdb.connect() as con:
            for nombre, esperado in [('Comercial Ejemplo SpA', True), ('Distribuidora Ejemplo Ltda.', True), ('Persona Ejemplo', False), ('Comercial Ejemplo SpA correo@ejemplo.test', False)]:
                with self.subTest(nombre=nombre):
                    self.assertEqual(con.execute(f"WITH x AS (SELECT ? AS nombre) SELECT {funcion} FROM x", [nombre]).fetchone()[0], esperado)
