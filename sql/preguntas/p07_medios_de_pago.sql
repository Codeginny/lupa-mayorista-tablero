-- P07 | ¿Cómo cambia el mix de efectivo, débito, crédito y otros medios? | Mercado Pago · eCommerce y Pagos · Cashea
-- Participación de cada medio por formato y año móvil, y el cambio en puntos contra el primer año.
WITH mix AS (
    SELECT d.anio_movil, d.anio_movil_etiqueta, f.formato_id, f.nombre AS formato,
           m.medio_pago_id, m.nombre AS medio_pago,
           sum(h.ventas_corrientes)
               / sum(sum(h.ventas_corrientes)) OVER (PARTITION BY d.anio_movil, f.formato_id)
               AS participacion
    FROM hecho_ventas_medio_pago AS h
    JOIN dim_fecha AS d USING (fecha_id)
    JOIN dim_formato AS f USING (formato_id)
    JOIN dim_medio_pago AS m USING (medio_pago_id)
    GROUP BY d.anio_movil, d.anio_movil_etiqueta, f.formato_id, f.nombre, m.medio_pago_id, m.nombre
)
SELECT anio_movil_etiqueta, formato, medio_pago, participacion,
       100 * (participacion - first_value(participacion) OVER (
           PARTITION BY formato_id, medio_pago_id ORDER BY anio_movil)) AS cambio_pp_desde_inicio
FROM mix
ORDER BY anio_movil, formato_id, medio_pago_id
