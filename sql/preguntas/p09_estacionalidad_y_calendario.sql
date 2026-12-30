-- P09 | ¿Qué meses venden más que el promedio y qué eventos caen en ellos? | OLIVER (calendario comercial) · Cencosud (retail media)
-- Factor estacional = serie original / serie desestacionalizada, promediado por mes del año,
-- con LEFT JOIN al calendario comercial para nombrar los eventos de cada mes.
WITH factor AS (
    SELECT d.mes, d.nombre_mes, f.formato_id, f.nombre AS formato,
           avg(v.indice_original / v.indice_desestacionalizado) AS factor_estacional
    FROM hecho_ventas AS v
    JOIN dim_fecha AS d USING (fecha_id)
    JOIN dim_formato AS f USING (formato_id)
    GROUP BY ALL
),
eventos AS (
    SELECT d.mes, string_agg(DISTINCT c.evento, ', ' ORDER BY c.evento) AS eventos
    FROM calendario_comercial AS c
    JOIN dim_fecha AS d USING (fecha_id)
    GROUP BY d.mes
)
SELECT factor.mes, nombre_mes, formato, factor_estacional,
       100 * (factor_estacional - 1) AS sobre_promedio_pct,
       coalesce(eventos.eventos, '') AS eventos
FROM factor
LEFT JOIN eventos USING (mes)
ORDER BY factor.mes, formato_id
