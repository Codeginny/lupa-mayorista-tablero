import pandas as pd
import pytest

from lupa import modelo, preguntas
from lupa.config import RUTA_LIMPIO

FILAS = {"T01": 96, "T02": 1008, "T03": 384, "T04": 48, "T05": 8, "T06": 32}


@pytest.fixture(scope="module")
def salida(tmp_path_factory):
    carpeta = tmp_path_factory.mktemp("tablero")
    modelo.construir(RUTA_LIMPIO, carpeta / "lupa.duckdb")
    return carpeta / "tablero", preguntas.tablero(carpeta / "lupa.duckdb", carpeta / "tablero")


@pytest.fixture(scope="module")
def t(salida):
    return salida[1]


def test_filas_de_cada_tabla(t):
    assert {codigo: len(tabla) for codigo, tabla in t.items()} == FILAS


def test_las_tablas_del_repo_estan_al_dia(salida):
    carpeta, _ = salida
    for archivo in carpeta.glob("*.csv"):
        assert archivo.read_bytes() == (preguntas.RUTA_TABLERO / archivo.name).read_bytes()


def test_columnas_con_nombres_legibles(t):
    for tabla in t.values():
        assert all("_" not in columna for columna in tabla.columns)


@pytest.mark.parametrize("codigo", ["T02", "T03"])
def test_participaciones_suman_100_por_mes_y_formato(t, codigo):
    sumas = t[codigo].groupby(["Período", "Formato"])["Participación en el mes"].sum()
    assert sumas.tolist() == pytest.approx([1] * 96)


def test_online_marca_los_ocho_meses_con_evento(t):
    eventos = t["T04"]["Evento de comercio electrónico"]
    assert (eventos != "Sin evento").sum() == 8


def test_anual_participacion_suma_100(t):
    sumas = t["T05"].groupby("Año móvil")["Participación en los dos formatos (real)"].sum()
    assert sumas.tolist() == pytest.approx([1] * 4)


def test_ventas_coincide_con_la_pregunta_p01(t):
    ventas = t["T01"].dropna(subset=["Variación interanual real"])
    p01 = pd.read_csv(preguntas.RUTA_RESULTADOS / "p01_crecimiento_real_mensual.csv")
    assert ventas["Variación interanual real"].round(6).tolist() == p01["var_constantes"].tolist()
