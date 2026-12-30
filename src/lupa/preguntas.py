"""Corre las consultas de `sql/preguntas/` y `sql/tablero/` y exporta cada resultado a CSV.

- `data/resultados/`: una tabla por pregunta de negocio, con los hallazgos.
- `data/tablero/`: tablas planas, con nombres legibles, que lee Looker Studio.

Cada carpeta lleva un `indice.csv` con el código, la descripción y el archivo de cada consulta.

Uso:
    python -m lupa.preguntas            (arma el modelo si no existe)
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import duckdb
import pandas as pd

from lupa import modelo
from lupa.config import RAIZ, RUTA_DB, RUTA_SQL

RUTA_RESULTADOS = RAIZ / "data" / "resultados"
RUTA_TABLERO = RAIZ / "data" / "tablero"


@dataclass(frozen=True)
class Pregunta:
    codigo: str
    pregunta: str
    para: str
    archivo: str
    sql: str


def leer_preguntas(carpeta: Path = RUTA_SQL / "preguntas") -> list[Pregunta]:
    preguntas = []
    for archivo in sorted(carpeta.glob("*.sql")):
        sql = archivo.read_text(encoding="utf-8")
        codigo, pregunta, para = modelo.encabezado(sql)
        preguntas.append(Pregunta(codigo, pregunta, para, archivo.stem, sql))
    return preguntas


def responder(db: Path = RUTA_DB, salida: Path = RUTA_RESULTADOS,
              carpeta: Path = RUTA_SQL / "preguntas") -> dict[str, pd.DataFrame]:
    if not db.exists():
        modelo.construir(db=db)
    salida.mkdir(parents=True, exist_ok=True)
    respuestas, indice = {}, []
    with duckdb.connect(str(db), read_only=True) as conexion:
        for pregunta in leer_preguntas(carpeta):
            tabla = conexion.execute(pregunta.sql).df()
            numericas = tabla.select_dtypes("number").columns
            tabla.round(dict.fromkeys(numericas, 6)).to_csv(
                salida / f"{pregunta.archivo}.csv", index=False, date_format="%Y-%m-%d")
            respuestas[pregunta.codigo] = tabla
            indice.append({"codigo": pregunta.codigo, "pregunta": pregunta.pregunta,
                           "para": pregunta.para, "archivo": f"{pregunta.archivo}.csv",
                           "filas": len(tabla)})
    pd.DataFrame(indice).to_csv(salida / "indice.csv", index=False)
    return respuestas


def tablero(db: Path = RUTA_DB, salida: Path = RUTA_TABLERO) -> dict[str, pd.DataFrame]:
    return responder(db, salida, RUTA_SQL / "tablero")


if __name__ == "__main__":
    for carpeta, correr in (("preguntas", responder), ("tablero", tablero)):
        lista = leer_preguntas(RUTA_SQL / carpeta)
        for pregunta, (codigo, tabla) in zip(lista, correr().items(), strict=True):
            print(f"{codigo} {len(tabla):>4} filas  {pregunta.pregunta}")
