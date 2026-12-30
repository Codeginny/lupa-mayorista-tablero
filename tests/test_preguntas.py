import pandas as pd
import pytest

from lupa import modelo, preguntas
from lupa.config import RUTA_LIMPIO


@pytest.fixture(scope="module")
def salida(tmp_path_factory):
    carpeta = tmp_path_factory.mktemp("preguntas")
    modelo.construir(RUTA_LIMPIO, carpeta / "lupa.duckdb")
    respuestas = preguntas.responder(carpeta / "lupa.duckdb", carpeta / "resultados")
    return carpeta / "resultados", respuestas


@pytest.fixture(scope="module")
def r(salida):
    return salida[1]


def test_diez_preguntas_con_encabezado_completo():
    lista = preguntas.leer_preguntas()
    assert [p.codigo for p in lista] == [f"P{n:02d}" for n in range(1, 11)]
    assert all("?" in p.pregunta for p in lista)
    assert all(p.para for p in lista)


def test_cada_pregunta_exporta_su_csv(salida):
    carpeta, respuestas = salida
    indice = pd.read_csv(carpeta / "indice.csv")
    assert len(indice) == 10
    for fila in indice.itertuples():
        exportado = pd.read_csv(carpeta / fila.archivo)
        assert len(exportado) == fila.filas == len(respuestas[fila.codigo]) > 0


def test_los_resultados_del_repo_estan_al_dia(salida):
    carpeta, _ = salida
    for archivo in carpeta.glob("*.csv"):
        assert archivo.read_bytes() == (preguntas.RUTA_RESULTADOS / archivo.name).read_bytes()


def test_p01_compara_36_meses_por_formato(r):
    assert len(r["P01"]) == 72
    assert r["P01"]["periodo"].min() == pd.Timestamp("2023-11-01")


def test_p02_coincide_con_pandas(r):
    ventas = pd.read_csv(RUTA_LIMPIO / "ventas.csv", parse_dates=["periodo"])
    ventas["anio_movil"] = ventas["periodo"].dt.year + (ventas["periodo"].dt.month >= 11)
    esperado = ventas.groupby(["anio_movil", "formato"])["ventas_constantes"].sum()
    nombres = {"Supermercados": "supermercado", "Autoservicios mayoristas": "mayorista"}
    for fila in r["P02"].itertuples():
        assert fila.ventas_constantes == pytest.approx(
            esperado[(fila.anio_movil, nombres[fila.formato])])
    primer_anio = r["P02"][r["P02"]["anio_movil"] == 2023]
    assert (primer_anio["var_constantes_acumulada"] == 0).all()


def test_p03_un_piso_y_un_techo_por_formato(r):
    marcas = r["P03"].dropna(subset=["marca"]).groupby(["formato", "marca"]).size()
    assert (marcas == 1).all() and len(marcas) == 4
    assert (r["P03"]["sobre_el_piso"] >= 0).all()


@pytest.mark.parametrize("columna", ["participacion_inicial", "participacion_final"])
def test_p04_participaciones_suman_100(r, columna):
    assert r["P04"].groupby("formato")[columna].sum().tolist() == pytest.approx([1, 1])


def test_p05_solo_rubros_de_alimentos(r):
    assert len(r["P05"]) == 7 + 6   # los mayoristas no tienen rotisería
    assert (r["P05"]["var_ipc_alimentos"].nunique()) == 1


def test_p06_online_con_eventos_de_comercio_electronico(r):
    online = r["P06"]
    assert len(online) == 48
    assert online["participacion_online"].between(0, 1).all()
    assert (online["evento_ecommerce"].fillna("") != "").sum() == 8


def test_p07_mix_suma_100_por_anio_y_formato(r):
    sumas = r["P07"].groupby(["anio_movil_etiqueta", "formato"])["participacion"].sum()
    assert sumas.tolist() == pytest.approx([1] * 8)


def test_p08_participacion_del_mayorista(r):
    assert len(r["P08"]) == 4
    assert r["P08"]["participacion_mayorista_constantes"].between(0, 1).all()


def test_p09_doce_meses_por_formato(r):
    assert len(r["P09"]) == 24
    diciembre = r["P09"][r["P09"]["mes"] == 12]
    assert (diciembre["factor_estacional"] > 1).all()


def test_p10_correlaciones_validas(r):
    for columna in ("correlacion_niveles", "correlacion_diferencias"):
        assert r["P10"][columna].between(-1, 1).all()
    assert (r["P10"]["meses"] == 48).all()
