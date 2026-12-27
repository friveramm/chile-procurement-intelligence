"""Regresiones del filtro y el grano orden-producto del dashboard."""
import unittest
from decimal import Decimal

try:
    import duckdb
except ImportError:
    duckdb = None

if duckdb is not None:
    from chile_procurement.dashboard.consultas import consultar


@unittest.skipIf(duckdb is None, "Requiere el entorno .venv-dbt")
class TestConsultas(unittest.TestCase):
    def setUp(self):
        self.con = duckdb.connect()
        self.addCleanup(self.con.close)
        self.con.execute("""
            CREATE SCHEMA marts;
            CREATE TABLE marts.detalle_tipo_ti (
                orden VARCHAR, fecha_envio DATE, organismo VARCHAR, organismo_nombre VARCHAR,
                unidad VARCHAR, unidad_nombre VARCHAR, tipo_institucional VARCHAR,
                evidencia_tipo VARCHAR, sector_publicado VARCHAR, region_codigo VARCHAR,
                region_nombre VARCHAR, comuna_codigo VARCHAR, comuna VARCHAR,
                rubro VARCHAR, producto VARCHAR, producto_nombre VARCHAR, neto_ti_clp DECIMAL(38,13)
            );
            INSERT INTO marts.detalle_tipo_ti VALUES
                ('A', '2025-01-01', '1', 'Uno', 'U', 'Unidad', 'T', 'Código', 'Sector', '08', 'Biobío', '08101', 'Concepción', 'Hardware', 'P', 'Producto P', 100),
                ('A', '2025-01-01', '1', 'Uno', 'U', 'Unidad', 'T', 'Código', 'Sector', '08', 'Biobío', '08101', 'Concepción', 'Hardware', 'Q', 'Producto Q', 50),
                ('B', '2025-02-01', '1', 'Uno', 'U', 'Unidad', 'T', 'Código', 'Sector', '08', 'Biobío', NULL, NULL, 'Hardware', 'P', 'Producto P', NULL),
                ('C', '2025-02-01', '2', 'Dos', 'V', 'Unidad V', 'S', 'Sector', 'Sector', '13', 'Metropolitana', '13101', 'Santiago', 'Hardware', 'P', 'Producto P', 200);
            CREATE TABLE marts.lineas_ti (
                orden VARCHAR, producto VARCHAR, item VARCHAR,
                especificacion_comprador VARCHAR, especificacion_proveedor VARCHAR,
                cantidad DECIMAL(38,13), unidad_medida VARCHAR, moneda VARCHAR,
                precio_unitario DECIMAL(38,13), neto_publicado DECIMAL(38,13), neto_elegible DECIMAL(38,13)
            );
            INSERT INTO marts.lineas_ti VALUES
                ('A','P','1','Impresión dúplex','Modelo A',2,'Unidad','CLP',25,50,50),
                ('A','P','2','Impresión a color','Modelo B',1,'Unidad','CLP',50,50,50),
                ('A','Q','3','Otro producto','Modelo A',1,'Unidad','CLP',50,50,50),
                ('B','P','4',NULL,'Modelo A',1,'Unidad','USD',10,10,NULL),
                ('C','P','5','Impresión dúplex','Modelo X',1,'Unidad','CLP',200,200,200);
            CREATE VIEW marts.detalle_lineas_ti AS
                SELECT d.* EXCLUDE (neto_ti_clp), l.* EXCLUDE (orden, producto), l.neto_elegible AS neto_ti_clp,
                       CASE WHEN item IN ('1','4') THEN 'Arriendo' ELSE 'Compra de bienes' END AS naturaleza,
                       'Especificación del comprador' AS evidencia_naturaleza, NULL::VARCHAR AS nombre_orden,
                       NULL::VARCHAR AS licitacion, NULL::VARCHAR AS nombre_licitacion,
                       CASE WHEN item='2' THEN 'Compuesto detectado' WHEN item='3' THEN 'Listado por revisar' ELSE 'Sin señal de composición' END AS composicion,
                       CASE WHEN item='2' THEN ['Teclados','Mouse'] ELSE []::VARCHAR[] END AS familias_mencionadas,
                       'Ejemplo sintético' AS evidencia_composicion,
                       CASE WHEN d.orden='A' THEN 'vendor-1' ELSE 'vendor-2' END AS proveedor_key,
                       CASE WHEN d.orden='A' THEN 'Comercial Ejemplo SpA' ELSE 'P-ejemplo' END AS vendedor_nombre,
                       CASE WHEN d.orden='A' THEN 'Denominación empresarial publicada' ELSE 'Alias · denominación no corroborada' END AS evidencia_vendedor, NULL::VARCHAR AS fuente_vendedor,
                       CASE WHEN item='1' THEN 'Cargo fijo' ELSE 'Sin evidencia suficiente' END AS concepto_cobro,
                       CASE WHEN item='1' THEN 'Renovación explícita' ELSE 'No identificada' END AS renovacion
                FROM marts.detalle_tipo_ti d JOIN marts.lineas_ti l USING (orden, producto)
        """)

    def test_total_y_filtros(self):
        total = consultar(self.con, {})['total']
        self.assertEqual(total['ordenes'], 3)
        self.assertEqual(total['entidades'], 2)
        self.assertEqual(total['neto'], Decimal('350'))
        self.assertEqual(total['ordenes_con_neto'], 2)
        corte = consultar(self.con, {'tipo': 'T', 'producto': 'P', 'region': '08', 'nivel': 'unidad'})
        self.assertEqual(corte['total']['ordenes'], 2)
        self.assertEqual(corte['total']['neto'], Decimal('100'))
        self.assertEqual(corte['detalle'][0]['codigo'], 'U')
        self.assertEqual(len(corte['mensual']), 12)
        self.assertEqual(corte['mensual'][1]['ordenes'], 1)
        self.assertIsNone(corte['mensual'][1]['neto'])
        self.assertEqual(corte['mensual'][2]['ordenes'], 0)
        self.assertIsNone(corte['mensual'][2]['neto'])
        self.assertEqual(len(corte['mensual_tipo']), 12)

    def test_comuna_sin_dato_y_seleccion_vacia(self):
        corte = consultar(self.con, {'region': '08', 'comuna': '__sin_dato__'})
        self.assertEqual(corte['total']['ordenes'], 1)
        self.assertIsNone(corte['total']['neto'])
        vacio = consultar(self.con, {'tipo': "T' OR 1=1 --"})
        self.assertEqual(vacio['total']['ordenes'], 0)
        self.assertIsNone(vacio['total']['neto'])
        self.assertEqual(vacio['detalle'], [])

    def test_filtro_mes_invalido(self):
        with self.assertRaises(ValueError):
            consultar(self.con, {'mes': '13'})

    def test_lineas_del_producto_y_busqueda(self):
        filtros = {"producto": "P", "region": "08", "nivel": "linea"}
        resultado = consultar(self.con, filtros)
        self.assertEqual(resultado["cantidad"], 3)
        self.assertEqual(resultado["total"]["ordenes"], 2)
        self.assertEqual(resultado["total"]["neto"], Decimal("100"))
        self.assertEqual({r["item"] for r in resultado["detalle"]}, {"1", "2", "4"})
        excluida = next(r for r in resultado["detalle"] if r["item"] == "4")
        self.assertEqual(excluida["moneda"], "USD")
        self.assertIsNone(excluida["neto_elegible"])
        buscado = consultar(self.con, {**filtros, "busqueda": "duplex"})
        self.assertEqual(buscado["cantidad"], 1)
        self.assertEqual(buscado["detalle"][0]["item"], "1")
        self.assertEqual(buscado["total"], resultado["total"])
        proveedor = consultar(self.con, {**filtros, "busqueda": "modelo a"})
        self.assertEqual(proveedor["cantidad"], 2)
        self.assertEqual(consultar(self.con, {**filtros, "busqueda": "' OR 1=1 --"})["cantidad"], 0)

    def test_naturaleza_recalcula_neto_al_grano_item(self):
        base = {"producto":"P", "region":"08", "nivel":"linea"}
        completo = consultar(self.con, base)
        arriendo = consultar(self.con, {**base, "naturaleza":"Arriendo"})
        compra = consultar(self.con, {**base, "naturaleza":"Compra de bienes"})
        self.assertEqual(completo["total"]["items"], 3)
        self.assertEqual(arriendo["total"]["ordenes"], 2)
        self.assertEqual(arriendo["total"]["neto"], Decimal("50"))
        self.assertEqual(compra["total"]["neto"], Decimal("50"))
        self.assertEqual(arriendo["total"]["neto"] + compra["total"]["neto"], completo["total"]["neto"])
        self.assertEqual({r["item"] for r in arriendo["detalle"]}, {"1", "4"})
        renovacion = consultar(self.con, {**base,"naturaleza":"Arriendo","renovacion":"Renovación explícita"})
        self.assertEqual(renovacion["total"]["items"], 1)
        self.assertEqual(renovacion["total"]["neto"], Decimal("50"))
        cobro = consultar(self.con, {**base,"naturaleza":"Arriendo","cobro":"Cargo fijo"})
        self.assertEqual(cobro["total"]["items"], 1)

    def test_composicion_y_vendedores_conservan_montos(self):
        total = consultar(self.con, {})["total"]
        self.assertEqual(total["items_compuestos"], 1)
        self.assertEqual(total["neto_compuesto"], Decimal("50"))
        self.assertEqual(total["items_revision"], 1)
        compuesto = consultar(self.con, {"producto":"P","composicion":"Compuesto detectado","nivel":"linea"})
        self.assertEqual(compuesto["cantidad"], 1)
        self.assertEqual(compuesto["total"]["neto"], Decimal("50"))
        ranking = consultar(self.con, {"nivel":"vendedor","metrica":"neto"})
        self.assertEqual(ranking["cantidad"], 2)
        self.assertEqual(ranking["detalle"][0]["codigo"], "vendor-2")
        self.assertEqual(sum(r["neto"] for r in ranking["detalle"]), total["neto"])
        tienda = consultar(self.con, {"vendedor":"vendor-1","producto":"P","nivel":"linea"})
        self.assertEqual(tienda["total"]["ordenes"], 1)
        self.assertEqual(tienda["total"]["neto"], Decimal("100"))
        self.assertEqual(tienda["detalle"][0]["vendedor_nombre"], "Comercial Ejemplo SpA")
