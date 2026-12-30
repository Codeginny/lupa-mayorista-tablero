"""Arma el modelo estrella en DuckDB: staging → dimensiones → controles de calidad → hechos.

Si algún control bloqueante encuentra errores, los hechos no se arman y el comando falla
con el detalle. Las advertencias quedan registradas pero no frenan.

Uso:
    python -m lupa.modelo
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import duckdb
import pandas as pd

from lupa.config import DESDE, HASTA, RUTA_DB, RUTA_LIMPIO, RUTA_MANUAL, RUTA_SQL

TABLAS_MODELO = ["dim_fecha", "dim_formato", "dim_rubro", "dim_medio_pago", "dim_canal",
                 "hecho_ventas", "hecho_ventas_rubro", "hecho_ventas_medio_pago",
                 "hecho_ventas_canal", "hecho_ipc", "calendario_comercial"]


@dataclass(frozen=True)
class Control:
    codigo: str
    severidad: str
    descripcion: str
    sql: str


@dataclass
class Resultado:
    controles: pd.DataFrame
    errores: pd.DataFrame
    filas: dict[str, int]

    @property
    def bloqueantes(self) -> int:
        return int(self.errores["severidad"].eq("bloqueante").sum())


class ErrorDeCalidad(Exception):
    def __init__(self, errores: pd.DataFrame):
        self.errores = errores
        super().__init__(f"{len(errores)} errores bloqueantes:\n{errores.to_string(index=False)}")


def correr_sql(conexion: duckdb.DuckDBPyConnection, sql: str, **parametros) -> None:
    """Corre cada sentencia del texto pasándole sólo los parámetros que usa."""
    for sentencia in conexion.extract_statements(sql):
        usados = {k: v for k, v in parametros.items() if f"${k}" in sentencia.query}
        conexion.execute(sentencia, usados)


def encabezado(sql: str) -> list[str]:
    """Las partes de la primera línea de un archivo SQL: `-- parte | parte | parte`."""
    return [parte.strip() for parte in sql.splitlines()[0].removeprefix("--").split("|")]


def leer_controles(carpeta: Path = RUTA_SQL / "calidad") -> list[Control]:
    controles = []
    for archivo in sorted(carpeta.glob("dq*.sql")):
        sql = archivo.read_text(encoding="utf-8")
        codigo, severidad, descripcion = encabezado(sql)
        if severidad not in {"bloqueante", "advertencia"}:
            raise ValueError(f"{archivo.name}: severidad desconocida «{severidad}»")
        controles.append(Control(codigo, severidad, descripcion, sql))
    return controles


def controlar(conexion: duckdb.DuckDBPyConnection,
              controles: list[Control]) -> tuple[pd.DataFrame, pd.DataFrame]:
    resumen, errores = [], []
    for control in controles:
        hallados = conexion.execute(control.sql).df()
        hallados.columns = ["periodo", "formato", "detalle"]
        hallados.insert(0, "codigo", control.codigo)
        hallados.insert(1, "severidad", control.severidad)
        errores.append(hallados)
        resumen.append({"codigo": control.codigo, "severidad": control.severidad,
                        "descripcion": control.descripcion, "errores": len(hallados)})
    return pd.DataFrame(resumen), pd.concat(errores, ignore_index=True)


def construir(limpio: Path = RUTA_LIMPIO, db: Path = RUTA_DB, desde: date = DESDE,
              hasta: date = HASTA, manual: Path = RUTA_MANUAL) -> Resultado:
    db.parent.mkdir(parents=True, exist_ok=True)
    db.unlink(missing_ok=True)
    with duckdb.connect(str(db)) as conexion:
        parametros = {"ventas": str(limpio / "ventas.csv"), "ipc": str(limpio / "ipc.csv"),
                      "calendario": str(manual / "calendario_comercial.csv"),
                      "desde": desde, "hasta": hasta}
        for paso in ("01_staging.sql", "02_dimensiones.sql"):
            correr_sql(conexion, (RUTA_SQL / paso).read_text(encoding="utf-8"), **parametros)

        controles, errores = controlar(conexion, leer_controles())
        conexion.register("controles_df", controles)
        conexion.register("errores_df", errores)
        conexion.execute("CREATE TABLE control_calidad AS SELECT * FROM controles_df")
        conexion.execute("CREATE TABLE errores_calidad AS SELECT * FROM errores_df")

        bloqueantes = errores[errores["severidad"] == "bloqueante"]
        if len(bloqueantes):
            raise ErrorDeCalidad(bloqueantes)

        correr_sql(conexion, (RUTA_SQL / "03_hechos.sql").read_text(encoding="utf-8"))
        filas = {tabla: conexion.execute(f"SELECT count(*) FROM {tabla}").fetchone()[0]
                 for tabla in TABLAS_MODELO}
    return Resultado(controles, errores, filas)


def resumen(resultado: Resultado) -> str:
    lineas = ["Tablas del modelo:"]
    lineas += [f"  {tabla:<26} {filas:>5} filas" for tabla, filas in resultado.filas.items()]
    lineas.append("Controles de calidad:")
    for fila in resultado.controles.itertuples():
        lineas.append(f"  {fila.codigo} {fila.severidad:<11} {fila.errores:>3}  {fila.descripcion}")
    advertencias = resultado.errores[resultado.errores["severidad"] == "advertencia"]
    if len(advertencias):
        lineas.append("Advertencias para revisar:")
        for fila in advertencias.itertuples():
            cuando = f"{fila.periodo:%Y-%m}" if pd.notna(fila.periodo) else "—"
            formato = fila.formato if isinstance(fila.formato, str) else ""
            lineas.append(f"  {fila.codigo} {cuando} {formato} {fila.detalle}".rstrip())
    return "\n".join(lineas)


if __name__ == "__main__":
    try:
        print(resumen(construir()))
    except ErrorDeCalidad as error:
        sys.exit(str(error))
