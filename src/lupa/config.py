"""Fuentes, período del recorte y rutas del proyecto."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
RUTA_CRUDO = RAIZ / "data" / "crudo"
RUTA_LIMPIO = RAIZ / "data" / "limpio"
RUTA_MANUAL = RAIZ / "data" / "manual"
RUTA_FUENTES = RUTA_CRUDO / "fuentes.json"
RUTA_DB = RAIZ / "data" / "lupa.duckdb"
RUTA_SQL = RAIZ / "sql"

# 48 meses: el último con dato a precios constantes en los dos formatos y los 47 anteriores.
DESDE = date(2022, 11, 1)
HASTA = date(2026, 10, 1)

LICENCIA = "Creative Commons Attribution 4.0 (datos.gob.ar)"


@dataclass(frozen=True)
class Fuente:
    archivo: str
    titulo: str
    url: str
    pagina: str
    organismo: str = "INDEC, publicado por la Subsecretaría de Programación Macroeconómica"


FUENTES: dict[str, Fuente] = {
    "supermercados": Fuente(
        archivo="supermercados.csv",
        titulo="Ventas en supermercados",
        url="https://infra.datos.gob.ar/catalog/sspm/dataset/455/distribution/455.1/download/"
            "ventas-totales-supermercados-2.csv",
        pagina="https://datos.gob.ar/dataset/ventas-en-supermercados",
    ),
    "mayoristas": Fuente(
        archivo="mayoristas.csv",
        titulo="Ventas en autoservicios mayoristas",
        url="https://infra.datos.gob.ar/catalog/sspm/dataset/456/distribution/456.1/download/"
            "ventas-totales-autoservicios-mayoristas.csv",
        pagina="https://datos.gob.ar/dataset/ventas-en-autoservicios-mayoristas",
    ),
    "ipc_general": Fuente(
        archivo="ipc_general.csv",
        titulo="Índice de Precios al Consumidor. Nivel general. Base diciembre 2016. Mensual",
        url="https://infra.datos.gob.ar/catalog/sspm/dataset/145/distribution/145.3/download/"
            "indice-precios-al-consumidor-nivel-general-base-diciembre-2016-mensual.csv",
        pagina="https://datos.gob.ar/dataset/"
               "indice-de-precios-al-consumidor-nacional-ipc-base-diciembre-2016",
    ),
    "ipc_capitulos": Fuente(
        archivo="ipc_capitulos.csv",
        titulo="Índice de Precios al Consumidor por capítulos. Base diciembre 2016. Mensual",
        url="https://infra.datos.gob.ar/catalog/sspm/dataset/145/distribution/145.5/download/"
            "indice-precios-al-consumidor-apertura-por-capitulos-base-diciembre-2016-mensual.csv",
        pagina="https://datos.gob.ar/dataset/"
               "indice-de-precios-al-consumidor-nacional-ipc-base-diciembre-2016",
    ),
}
