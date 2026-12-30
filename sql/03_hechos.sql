-- Tablas de hechos. Comparten las dimensiones de fecha y formato (constelación):
-- el total a nivel mes, y cada apertura en formato largo con su propia dimensión.
-- UNPIVOT descarta los vacíos, así que las aperturas que el INDEC no publica no generan filas.

CREATE OR REPLACE TABLE hecho_ventas AS
SELECT
    year(v.periodo) * 100 + month(v.periodo) AS fecha_id,
    f.formato_id,
    v.ventas_corrientes,
    v.ventas_constantes,
    v.indice_original,
    v.indice_desestacionalizado,
    v.indice_tendencia_ciclo
FROM stg_ventas AS v
JOIN dim_formato AS f USING (formato)
ORDER BY fecha_id, f.formato_id;

CREATE OR REPLACE TABLE hecho_ventas_rubro AS
WITH largo AS (
    UNPIVOT (SELECT periodo, formato, COLUMNS('^rubro_') FROM stg_ventas)
    ON COLUMNS('^rubro_') INTO NAME columna VALUE ventas_corrientes
)
SELECT
    year(l.periodo) * 100 + month(l.periodo) AS fecha_id,
    f.formato_id,
    r.rubro_id,
    l.ventas_corrientes
FROM largo AS l
JOIN dim_formato AS f USING (formato)
JOIN dim_rubro AS r ON l.columna = 'rubro_' || r.rubro
ORDER BY fecha_id, f.formato_id, r.rubro_id;

CREATE OR REPLACE TABLE hecho_ventas_medio_pago AS
WITH largo AS (
    UNPIVOT (SELECT periodo, formato, COLUMNS('^pago_') FROM stg_ventas)
    ON COLUMNS('^pago_') INTO NAME columna VALUE ventas_corrientes
)
SELECT
    year(l.periodo) * 100 + month(l.periodo) AS fecha_id,
    f.formato_id,
    m.medio_pago_id,
    l.ventas_corrientes
FROM largo AS l
JOIN dim_formato AS f USING (formato)
JOIN dim_medio_pago AS m ON l.columna = 'pago_' || m.medio_pago
ORDER BY fecha_id, f.formato_id, m.medio_pago_id;

CREATE OR REPLACE TABLE hecho_ventas_canal AS
WITH largo AS (
    UNPIVOT (SELECT periodo, formato, COLUMNS('^canal_') FROM stg_ventas)
    ON COLUMNS('^canal_') INTO NAME columna VALUE ventas_corrientes
)
SELECT
    year(l.periodo) * 100 + month(l.periodo) AS fecha_id,
    f.formato_id,
    c.canal_id,
    l.ventas_corrientes
FROM largo AS l
JOIN dim_formato AS f USING (formato)
JOIN dim_canal AS c ON l.columna = 'canal_' || c.canal
ORDER BY fecha_id, f.formato_id, c.canal_id;

CREATE OR REPLACE TABLE calendario_comercial AS
SELECT
    year(periodo) * 100 + month(periodo) AS fecha_id,
    evento,
    tipo,
    detalle,
    fuente,
    verificado = 'si' AS verificado
FROM stg_calendario
ORDER BY fecha_id, evento;

CREATE OR REPLACE TABLE hecho_ipc AS
SELECT
    year(periodo) * 100 + month(periodo) AS fecha_id,
    ipc_general,
    ipc_alimentos,
    ipc_general_var_mensual,
    ipc_general_var_interanual,
    ipc_alimentos_var_mensual,
    ipc_alimentos_var_interanual
FROM stg_ipc
ORDER BY fecha_id;
