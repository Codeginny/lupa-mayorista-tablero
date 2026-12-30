"""Controles sobre los datos que están en el repo."""

import hashlib
import json

import pandas as pd
import pytest

from lupa import limpiar
from lupa.config import RAIZ, RUTA_CRUDO, RUTA_FUENTES, RUTA_LIMPIO

PAGOS = ["pago_efectivo", "pago_debito", "pago_credito", "pago_otros"]
CANALES = ["canal_salon", "canal_online"]
RUBROS = [columna for columna in limpiar.COLUMNAS_VENTAS if columna.startswith("rubro_")]
# Vacíos esperados: el INDEC no publica esas aperturas para los mayoristas.
VACIOS_MAYORISTA = {"canal_salon", "canal_online", "rubro_rotiseria"}


@pytest.fixture(scope="module")
def ventas() -> pd.DataFrame:
    return pd.read_csv(RUTA_LIMPIO / "ventas.csv", parse_dates=["periodo"])


@pytest.fixture(scope="module")
def ipc() -> pd.DataFrame:
    return pd.read_csv(RUTA_LIMPIO / "ipc.csv", parse_dates=["periodo"])


def test_ventas_tiene_48_meses_por_formato(ventas):
    assert len(ventas) == 96
    for _, grupo in ventas.groupby("formato"):
        assert grupo["periodo"].tolist() == limpiar.meses().tolist()


def test_ipc_tiene_48_meses_sin_vacios(ipc):
    assert ipc["periodo"].tolist() == limpiar.meses().tolist()
    assert not ipc.isna().any().any()


def test_vacios_solo_donde_el_indec_no_publica(ventas):
    vacios = ventas.isna()
    assert not vacios[ventas["formato"] == "supermercado"].any().any()
    mayorista = vacios[ventas["formato"] == "mayorista"]
    assert set(mayorista.columns[mayorista.any()]) == VACIOS_MAYORISTA
    assert mayorista[list(VACIOS_MAYORISTA)].all().all()


@pytest.mark.parametrize("apertura", [PAGOS, RUBROS, CANALES], ids=["pagos", "rubros", "canales"])
def test_las_aperturas_suman_las_ventas_corrientes(ventas, apertura):
    con_dato = ventas.dropna(subset=[c for c in apertura if c not in {"rubro_rotiseria"}])
    suma = con_dato[apertura].sum(axis=1, min_count=1)
    # Redondeo a tres decimales: hasta medio millar de pesos por columna sumada.
    assert (suma - con_dato["ventas_corrientes"]).abs().max() <= 0.0005 * len(apertura) + 1e-9


def test_montos_positivos(ventas):
    montos = ventas.drop(columns=["periodo", "formato"])
    assert (montos.fillna(1) > 0).all().all()


def test_cada_columna_esta_en_el_diccionario(ventas, ipc):
    diccionario = (RAIZ / "docs" / "diccionario.md").read_text(encoding="utf-8")
    for columna in [*ventas.columns, *ipc.columns]:
        assert f"`{columna}`" in diccionario, columna


def test_los_crudos_son_los_registrados():
    fuentes = json.loads(RUTA_FUENTES.read_text(encoding="utf-8"))
    for datos in fuentes.values():
        contenido = (RUTA_CRUDO / datos["archivo"]).read_bytes()
        assert hashlib.sha256(contenido).hexdigest() == datos["sha256"]


def test_limpiar_reproduce_los_csv_del_repo(tmp_path):
    limpiar.limpiar(RUTA_CRUDO, tmp_path)
    for archivo in ("ventas.csv", "ipc.csv"):
        assert (tmp_path / archivo).read_bytes() == (RUTA_LIMPIO / archivo).read_bytes()
