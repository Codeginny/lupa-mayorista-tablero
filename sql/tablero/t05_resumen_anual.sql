-- T05 | Totales por año móvil y formato, con participación del mayorista | Resumen · Supermercado contra mayorista
WITH anual AS (
    SELECT d.anio_movil, d.anio_movil_etiqueta, f.formato_id, f.nombre AS formato,
           sum(v.ventas_corrientes) AS corrientes,
           sum(v.ventas_constantes) AS constantes
    FROM hecho_ventas AS v
    JOIN dim_fecha AS d USING (fecha_id)
    JOIN dim_formato AS f USING (formato_id)
    GROUP BY d.anio_movil, d.anio_movil_etiqueta, f.formato_id, f.nombre
)
SELECT anio_movil_etiqueta AS "Año móvil",
       formato             AS "Formato",
       corrientes          AS "Ventas corrientes (millones de $)",
       constantes          AS "Ventas constantes (millones de $ de 2017)",
       constantes / lag(constantes) OVER w - 1         AS "Variación real contra el año anterior",
       constantes / first_value(constantes) OVER w - 1 AS "Variación real acumulada",
       constantes / sum(constantes) OVER (PARTITION BY anio_movil)
                           AS "Participación en los dos formatos (real)"
FROM anual
WINDOW w AS (PARTITION BY formato_id ORDER BY anio_movil)
ORDER BY anio_movil, formato_id
