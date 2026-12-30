"""Recorta los CSV crudos a 48 meses, pone nombres en español y unifica unidades.

Salidas:
    data/limpio/ventas.csv  96 filas: 48 meses × 2 formatos (supermercado y mayorista)
    data/limpio/ipc.csv     48 filas: IPC nacional general y de alimentos

Todos los montos quedan en millones de pesos. Los índices de la serie a precios
constantes quedan en base 2017 = 100, como los publica el INDEC.

Uso:
    python -m lupa.limpiar
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd

from lupa.config import DESDE, FUENTES, HASTA, RUTA_CRUDO, RUTA_LIMPIO

# Columna de salida → (columna en supermercados, columna en mayoristas).
# None: el formato no publica esa apertura.
MILLONES = {
    "ventas_corrientes": ("ventas_precios_corrientes", "ventas_precios_corrientes"),
    "ventas_constantes": ("ventas_precios_constantes", "ventas_precios_constantes"),
}
INDICES = {
    "indice_original": ("ventas_precios_constantes_original",) * 2,
    "indice_desestacionalizado": ("ventas_precios_constantes_desestacionalizada",) * 2,
    "indice_tendencia_ciclo": ("ventas_precios_constantes_tendencia_ciclo",) * 2,
}
# El INDEC publica estas aperturas en miles de pesos; se pasan a millones.
MILES = {
    "canal_salon": ("salon_ventas", "salon_de_ventas"),
    "canal_online": ("canales_on_line", "canales_on_line"),
    "pago_efectivo": ("efectivo", "efectivo"),
    "pago_debito": ("tarjetas_debito", "tarjetas_debito"),
    "pago_credito": ("tarjetas_credito", "tarjetas_credito"),
    "pago_otros": ("otros_medios", "otros_medios"),
    "rubro_bebidas": ("bebidas", "bebidas"),
    "rubro_almacen": ("almacen", "almacen"),
    "rubro_panaderia": ("panaderia", "panaderia"),
    "rubro_lacteos": ("lacteos", "lacteos"),
    "rubro_carnes": ("carnes", "carnes"),
    "rubro_verduleria_fruteria": ("verduleria_fruteria", "verduleria_fruteria"),
    "rubro_rotiseria": ("alimentos_preparados_rotiseria", None),
    "rubro_limpieza_perfumeria": ("articulos_limpieza_perfumeria",) * 2,
    "rubro_indumentaria_hogar": ("indumentaria_calzado_textiles_hogar",) * 2,
    "rubro_electronicos_hogar": ("electronicos_articulos_hogar",) * 2,
    "rubro_otros": ("otros", "otros"),
}
COLUMNAS_VENTAS = ["periodo", "formato", *MILLONES, *INDICES, *MILES]
FORMATOS = {"supermercado": 0, "mayorista": 1}


def meses(desde: date = DESDE, hasta: date = HASTA) -> pd.DatetimeIndex:
    return pd.date_range(desde, hasta, freq="MS")


def leer(ruta: Path) -> pd.DataFrame:
    tabla = pd.read_csv(ruta)
    tabla["periodo"] = pd.to_datetime(tabla.pop("indice_tiempo"))
    return tabla


def recortar(tabla: pd.DataFrame, desde: date = DESDE, hasta: date = HASTA) -> pd.DataFrame:
    esperados = meses(desde, hasta)
    tabla = tabla[tabla["periodo"].between(esperados[0], esperados[-1])]
    faltan = esperados.difference(tabla["periodo"])
    if len(faltan) or tabla["periodo"].duplicated().any():
        raise ValueError(f"El recorte no tiene los {len(esperados)} meses una sola vez; "
                         f"faltan: {[m.strftime('%Y-%m') for m in faltan]}")
    return tabla.sort_values("periodo").reset_index(drop=True)


def ventas_de(crudo: pd.DataFrame, formato: str) -> pd.DataFrame:
    posicion = FORMATOS[formato]
    salida = pd.DataFrame({"periodo": crudo["periodo"], "formato": formato})
    for grupo, divisor in ((MILLONES, 1), (INDICES, 1), (MILES, 1000)):
        for nueva, origenes in grupo.items():
            origen = origenes[posicion]
            salida[nueva] = crudo[origen] / divisor if origen else float("nan")
    return salida


def armar_ventas(supermercados: pd.DataFrame, mayoristas: pd.DataFrame,
                 desde: date = DESDE, hasta: date = HASTA) -> pd.DataFrame:
    partes = [ventas_de(recortar(supermercados, desde, hasta), "supermercado"),
              ventas_de(recortar(mayoristas, desde, hasta), "mayorista")]
    tabla = pd.concat(partes, ignore_index=True)
    return tabla.sort_values(["periodo", "formato"], key=_orden_formato)[COLUMNAS_VENTAS] \
        .reset_index(drop=True)


def _orden_formato(columna: pd.Series) -> pd.Series:
    return columna.map(FORMATOS) if columna.name == "formato" else columna


def armar_ipc(general: pd.DataFrame, capitulos: pd.DataFrame,
              desde: date = DESDE, hasta: date = HASTA) -> pd.DataFrame:
    """Las variaciones se calculan antes de recortar, así el primer mes también las tiene."""
    tabla = general[["periodo", "ipc_ng_nacional"]].merge(
        capitulos[["periodo", "ipc_alimentos_bebidas_no_alcoholicas_nacional"]], on="periodo")
    tabla = tabla.rename(columns={
        "ipc_ng_nacional": "ipc_general",
        "ipc_alimentos_bebidas_no_alcoholicas_nacional": "ipc_alimentos",
    }).sort_values("periodo")
    for indice in ("ipc_general", "ipc_alimentos"):
        tabla[f"{indice}_var_mensual"] = tabla[indice].pct_change(fill_method=None)
        tabla[f"{indice}_var_interanual"] = tabla[indice].pct_change(12, fill_method=None)
    return recortar(tabla, desde, hasta)


def guardar(tabla: pd.DataFrame, ruta: Path, decimales: int) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    numericas = tabla.select_dtypes("number").columns
    tabla.round(dict.fromkeys(numericas, decimales)).to_csv(
        ruta, index=False, date_format="%Y-%m-%d")


def limpiar(crudo: Path = RUTA_CRUDO, limpio: Path = RUTA_LIMPIO) -> dict[str, pd.DataFrame]:
    ventas = armar_ventas(leer(crudo / FUENTES["supermercados"].archivo),
                          leer(crudo / FUENTES["mayoristas"].archivo))
    ipc = armar_ipc(leer(crudo / FUENTES["ipc_general"].archivo),
                    leer(crudo / FUENTES["ipc_capitulos"].archivo))
    guardar(ventas, limpio / "ventas.csv", decimales=3)
    guardar(ipc, limpio / "ipc.csv", decimales=6)
    return {"ventas": ventas, "ipc": ipc}


if __name__ == "__main__":
    for nombre, tabla in limpiar().items():
        print(f"{nombre}: {len(tabla)} filas, {tabla['periodo'].min():%Y-%m} a "
              f"{tabla['periodo'].max():%Y-%m}")
