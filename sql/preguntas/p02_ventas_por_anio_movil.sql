-- P02 | ¿Cuánto vendió cada formato por año, en pesos de hoy y sin inflación? | Todas · GDN · Carrefour · Cencosud
-- CTE + GROUP BY por año móvil (noviembre a octubre) y LAG para la variación contra el año anterior.
WITH anual AS (
    SELECT d.anio_movil, d.anio_movil_etiqueta, f.formato_id, f.nombre AS formato,
           sum(v.ventas_corrientes) AS ventas_corrientes,
           sum(v.ventas_constantes) AS ventas_constantes
    FROM hecho_ventas AS v
    JOIN dim_fecha AS d USING (fecha_id)
    JOIN dim_formato AS f USING (formato_id)
    GROUP BY ALL
)
SELECT anio_movil, anio_movil_etiqueta, formato, ventas_corrientes, ventas_constantes,
       ventas_corrientes / lag(ventas_corrientes) OVER w - 1 AS var_corrientes,
       ventas_constantes / lag(ventas_constantes) OVER w - 1 AS var_constantes,
       ventas_constantes / first_value(ventas_constantes) OVER w - 1 AS var_constantes_acumulada
FROM anual
WINDOW w AS (PARTITION BY formato_id ORDER BY anio_movil)
ORDER BY anio_movil, formato_id
