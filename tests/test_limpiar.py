from datetime import date

import pandas as pd
import pytest

from lupa import limpiar

DESDE, HASTA = date(2024, 1, 1), date(2024, 3, 1)


def crudo(formato: str, meses: list[str]) -> pd.DataFrame:
    """Un CSV crudo mínimo con las columnas que publica el INDEC para cada formato."""
    posicion = limpiar.FORMATOS[formato]
    tabla = pd.DataFrame({"periodo": pd.to_datetime(meses)})
    for numero, grupo in enumerate((limpiar.MILLONES, limpiar.INDICES, limpiar.MILES)):
        for origenes in grupo.values():
            if origenes[posicion]:
                tabla[origenes[posicion]] = 1000.0 * (numero + 1)
    return tabla


MESES = ["2023-12-01", "2024-01-01", "2024-02-01", "2024-03-01", "2024-04-01"]


def test_recorta_al_periodo_pedido():
    tabla = limpiar.recortar(crudo("supermercado", MESES), DESDE, HASTA)
    assert tabla["periodo"].dt.strftime("%Y-%m").tolist() == ["2024-01", "2024-02", "2024-03"]


def test_falla_si_falta_un_mes():
    with pytest.raises(ValueError, match="2024-02"):
        limpiar.recortar(crudo("supermercado", ["2024-01-01", "2024-03-01"]), DESDE, HASTA)


def test_falla_si_un_mes_esta_repetido():
    with pytest.raises(ValueError):
        limpiar.recortar(crudo("supermercado", [*MESES, "2024-02-01"]), DESDE, HASTA)


def test_pasa_las_aperturas_de_miles_a_millones():
    ventas = limpiar.armar_ventas(crudo("supermercado", MESES), crudo("mayorista", MESES),
                                  DESDE, HASTA)
    fila = ventas.iloc[0]
    assert fila["ventas_corrientes"] == 1000.0
    assert fila["indice_original"] == 2000.0
    assert fila["pago_debito"] == 3.0


def test_una_fila_por_mes_y_formato_en_orden():
    ventas = limpiar.armar_ventas(crudo("supermercado", MESES), crudo("mayorista", MESES),
                                  DESDE, HASTA)
    assert len(ventas) == 6
    assert ventas["formato"].tolist()[:2] == ["supermercado", "mayorista"]
    assert ventas.columns.tolist() == limpiar.COLUMNAS_VENTAS


def test_mayorista_sin_rotiseria_queda_vacio():
    ventas = limpiar.armar_ventas(crudo("supermercado", MESES), crudo("mayorista", MESES),
                                  DESDE, HASTA)
    mayorista = ventas[ventas["formato"] == "mayorista"]
    assert mayorista["rubro_rotiseria"].isna().all()
    assert mayorista["canal_salon"].notna().all()


def test_ipc_calcula_variaciones_antes_de_recortar():
    meses = pd.date_range("2023-01-01", "2024-03-01", freq="MS")
    general = pd.DataFrame({"periodo": meses, "ipc_ng_nacional": [100.0 + i for i in range(15)]})
    capitulos = pd.DataFrame({"periodo": meses,
                              "ipc_alimentos_bebidas_no_alcoholicas_nacional": 100.0})
    ipc = limpiar.armar_ipc(general, capitulos, DESDE, HASTA)
    primero = ipc.iloc[0]
    assert len(ipc) == 3
    assert primero["ipc_general_var_mensual"] == pytest.approx(112 / 111 - 1)
    assert primero["ipc_general_var_interanual"] == pytest.approx(112 / 100 - 1)
    assert primero["ipc_alimentos_var_interanual"] == 0
