-- T01 | Ventas por mes y formato, con variación interanual, tendencia e IPC | Resumen · Supermercado contra mayorista
-- Una fila por mes y formato (96). Looker Studio lee mejor tablas planas: sin claves, con nombres legibles.
-- Sin columna «nov 2022»: Google Sheets lee esas etiquetas a veces como fecha y a veces como texto.
-- Looker Studio arma la etiqueta del mes con el formato de «Período».
WITH base AS (
    SELECT d.periodo, d.anio_movil_etiqueta, f.formato_id, f.nombre AS formato,
           v.ventas_corrientes, v.ventas_constantes, v.indice_desestacionalizado,
           avg(v.indice_desestacionalizado) OVER (
               PARTITION BY v.formato_id ORDER BY v.fecha_id
               ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)            AS promedio_movil_3m,
           v.ventas_corrientes / lag(v.ventas_corrientes, 12) OVER w - 1 AS var_corrientes,
           v.ventas_constantes / lag(v.ventas_constantes, 12) OVER w - 1 AS var_constantes,
           i.ipc_general_var_interanual,
           i.ipc_general_var_mensual
    FROM hecho_ventas AS v
    JOIN dim_fecha AS d USING (fecha_id)
    JOIN dim_formato AS f USING (formato_id)
    JOIN hecho_ipc AS i USING (fecha_id)
    WINDOW w AS (PARTITION BY v.formato_id ORDER BY v.fecha_id)
)
SELECT periodo                    AS "Período",
       anio_movil_etiqueta        AS "Año móvil",
       formato                    AS "Formato",
       ventas_corrientes          AS "Ventas corrientes (millones de $)",
       ventas_constantes          AS "Ventas constantes (millones de $ de 2017)",
       indice_desestacionalizado  AS "Índice desestacionalizado (2017 = 100)",
       promedio_movil_3m          AS "Promedio móvil 3 meses",
       var_corrientes             AS "Variación interanual a precios corrientes",
       var_constantes             AS "Variación interanual real",
       ipc_general_var_interanual AS "Inflación interanual",
       ipc_general_var_mensual    AS "Inflación mensual"
FROM base
ORDER BY periodo, formato_id
