from collections.abc import Callable
from datetime import date

import duckdb
import pandas as pd
import pytest

from lupa import modelo
from lupa.config import RUTA_LIMPIO

Cambio = Callable[[pd.DataFrame], pd.DataFrame]
MES = pd.Timestamp("2024-03-01")


def es(formato: str, periodo: pd.Timestamp = MES) -> Callable[[pd.DataFrame], pd.Series]:
    return lambda tabla: (tabla["formato"] == formato) & (tabla["periodo"] == periodo)


def construir_con(tmp_path, ventas: Cambio | None = None,
                  ipc: Cambio | None = None) -> tuple[set[str], modelo.Resultado | None]:
    """Arma el modelo con los CSV del repo modificados. Devuelve los controles que saltaron."""
    limpio = tmp_path / "limpio"
    limpio.mkdir()
    for nombre, cambio in (("ventas", ventas), ("ipc", ipc)):
        tabla = pd.read_csv(RUTA_LIMPIO / f"{nombre}.csv", parse_dates=["periodo"])
        (cambio(tabla) if cambio else tabla).to_csv(limpio / f"{nombre}.csv", index=False,
                                                    date_format="%Y-%m-%d")
    try:
        resultado = modelo.construir(limpio, tmp_path / "lupa.duckdb")
    except modelo.ErrorDeCalidad as error:
        return set(error.errores["codigo"]), None
    return set(resultado.errores["codigo"]), resultado


def poner(columna: str, valor) -> Cambio:
    def cambio(tabla):
        tabla.loc[es("supermercado")(tabla), columna] = valor
        return tabla
    return cambio


def sumar(columna: str, monto: float) -> Cambio:
    def cambio(tabla):
        tabla.loc[es("supermercado")(tabla), columna] += monto
        return tabla
    return cambio


@pytest.fixture(scope="module")
def real(tmp_path_factory) -> modelo.Resultado:
    return modelo.construir(RUTA_LIMPIO, tmp_path_factory.mktemp("real") / "lupa.duckdb")


def test_datos_reales_sin_errores(real):
    assert real.errores.empty
    assert len(real.controles) == 12


def test_filas_del_modelo(real):
    assert real.filas == {
        "dim_fecha": 48, "dim_formato": 2, "dim_rubro": 11, "dim_medio_pago": 4, "dim_canal": 2,
        "hecho_ventas": 96,
        "hecho_ventas_rubro": 48 * 11 + 48 * 10,   # los mayoristas no tienen rotisería
        "hecho_ventas_medio_pago": 96 * 4,
        "hecho_ventas_canal": 48 * 2,               # sólo supermercados
        "hecho_ipc": 48,
        "calendario_comercial": 32,
    }


def test_las_aperturas_del_modelo_cuadran_con_el_total(tmp_path):
    modelo.construir(RUTA_LIMPIO, tmp_path / "lupa.duckdb")
    with duckdb.connect(str(tmp_path / "lupa.duckdb"), read_only=True) as conexion:
        for hecho in ("hecho_ventas_rubro", "hecho_ventas_medio_pago"):
            diferencia = conexion.execute(f"""
                SELECT max(abs(a.suma - v.ventas_corrientes))
                FROM (SELECT fecha_id, formato_id, sum(ventas_corrientes) AS suma
                      FROM {hecho} GROUP BY ALL) AS a
                JOIN hecho_ventas AS v USING (fecha_id, formato_id)
            """).fetchone()[0]
            assert diferencia <= 0.01, hecho


def test_hechos_sin_claves_huerfanas(tmp_path):
    modelo.construir(RUTA_LIMPIO, tmp_path / "lupa.duckdb")
    claves = {"hecho_ventas_rubro": ("rubro_id", "dim_rubro"),
              "hecho_ventas_medio_pago": ("medio_pago_id", "dim_medio_pago"),
              "hecho_ventas_canal": ("canal_id", "dim_canal")}
    with duckdb.connect(str(tmp_path / "lupa.duckdb"), read_only=True) as conexion:
        for hecho, (clave, dimension) in claves.items():
            huerfanas = conexion.execute(f"""
                SELECT count(*) FROM {hecho} AS h
                LEFT JOIN dim_fecha USING (fecha_id)
                LEFT JOIN dim_formato AS f USING (formato_id)
                LEFT JOIN {dimension} AS d USING ({clave})
                WHERE dim_fecha.periodo IS NULL OR f.formato IS NULL OR d.nombre IS NULL
            """).fetchone()[0]
            assert huerfanas == 0, hecho


def quitar_fila(tabla):
    return tabla[~es("supermercado")(tabla)]


def duplicar_fila(tabla):
    return pd.concat([tabla, tabla[es("mayorista")(tabla)]])


@pytest.mark.parametrize(("cambio", "esperados"), [
    (quitar_fila, {"DQ01"}),
    (duplicar_fila, {"DQ01"}),
    (poner("periodo", pd.Timestamp("2027-01-01")), {"DQ01"}),
    (poner("formato", "hipermercado"), {"DQ01", "DQ02"}),
    (poner("ventas_constantes", None), {"DQ03"}),
    (poner("pago_debito", None), {"DQ04"}),
    (poner("rubro_rotiseria", 0.0), {"DQ05", "DQ07"}),
    (sumar("pago_credito", 5), {"DQ06"}),
    (sumar("rubro_carnes", 5), {"DQ07"}),
    (sumar("canal_online", 5), {"DQ08"}),
], ids=["falta-mes", "mes-repetido", "fuera-de-periodo", "formato-desconocido", "total-vacio",
        "apertura-vacia", "monto-cero", "pagos", "rubros", "canales"])
def test_cada_error_sembrado_frena_el_modelo(tmp_path, cambio, esperados):
    hallados, resultado = construir_con(tmp_path, ventas=cambio)
    assert resultado is None
    assert hallados == esperados


def test_el_vacio_esperado_de_los_mayoristas_no_es_error(tmp_path):
    hallados, resultado = construir_con(tmp_path)
    assert hallados == set()
    assert resultado is not None


def test_ipc_con_mes_faltante(tmp_path):
    hallados, _ = construir_con(tmp_path, ipc=lambda tabla: tabla[tabla["periodo"] != MES])
    assert hallados == {"DQ10"}


def test_las_advertencias_no_frenan_el_modelo(tmp_path):
    def salto(tabla):
        tabla.loc[es("mayorista")(tabla), "indice_desestacionalizado"] *= 1.5
        return tabla

    def deflacion(tabla):
        tabla.loc[tabla["periodo"] == MES, "ipc_general_var_mensual"] = -0.01
        return tabla

    hallados, resultado = construir_con(tmp_path, ventas=salto, ipc=deflacion)
    assert hallados == {"DQ09", "DQ11"}
    assert resultado is not None and resultado.bloqueantes == 0
    assert resultado.filas["hecho_ventas"] == 96
    # El salto de marzo y la vuelta de abril.
    assert len(resultado.errores[resultado.errores["codigo"] == "DQ09"]) == 2
    texto = modelo.resumen(resultado)
    assert "Advertencias para revisar" in texto and "2024-03 mayorista" in texto


def test_los_errores_quedan_en_la_base(tmp_path):
    with pytest.raises(modelo.ErrorDeCalidad):
        modelo.construir(RUTA_LIMPIO, tmp_path / "lupa.duckdb", desde=date(2022, 10, 1))
    with duckdb.connect(str(tmp_path / "lupa.duckdb"), read_only=True) as conexion:
        codigos = {fila[0] for fila in conexion.execute(
            "SELECT codigo FROM errores_calidad").fetchall()}
        tablas = {fila[0] for fila in conexion.execute("SHOW TABLES").fetchall()}
    assert codigos == {"DQ01", "DQ10"}
    assert "hecho_ventas" not in tablas


def test_evento_del_calendario_fuera_del_periodo(tmp_path):
    manual = tmp_path / "manual"
    manual.mkdir()
    calendario = pd.read_csv(modelo.RUTA_MANUAL / "calendario_comercial.csv")
    calendario.loc[0, "periodo"] = "2030-05-01"
    calendario.to_csv(manual / "calendario_comercial.csv", index=False)
    with pytest.raises(modelo.ErrorDeCalidad) as error:
        modelo.construir(RUTA_LIMPIO, tmp_path / "lupa.duckdb", manual=manual)
    assert set(error.value.errores["codigo"]) == {"DQ12"}


def test_severidad_desconocida(tmp_path):
    (tmp_path / "dq99_prueba.sql").write_text("-- DQ99 | grave | Prueba\nSELECT 1",
                                              encoding="utf-8")
    with pytest.raises(ValueError, match="grave"):
        modelo.leer_controles(tmp_path)
