-- P10 | Cuando la inflación del mes es más alta, ¿cambia el mix de medios de pago? | Mercado Pago · Cashea · eCommerce y Pagos
-- Correlación entre la inflación mensual y la participación de cada medio de pago, en dos versiones:
--   en niveles: ¿se mueven juntas a lo largo de los cuatro años?
--   en diferencias (cambio contra el mes anterior): ¿un mes con más inflación mueve el mix ese mes?
-- Si sólo correlacionan en niveles, comparten una tendencia (la inflación bajó y el mix cambió),
-- pero no hay relación mes a mes. Una correlación tampoco prueba causa.
WITH mensual AS (
    SELECT h.fecha_id, f.formato_id, f.nombre AS formato, m.medio_pago_id, m.nombre AS medio_pago,
           h.ventas_corrientes / sum(h.ventas_corrientes) OVER (PARTITION BY h.fecha_id, h.formato_id)
               AS participacion,
           i.ipc_general_var_mensual AS inflacion
    FROM hecho_ventas_medio_pago AS h
    JOIN dim_formato AS f USING (formato_id)
    JOIN dim_medio_pago AS m USING (medio_pago_id)
    JOIN hecho_ipc AS i USING (fecha_id)
),
con_diferencias AS (
    SELECT *,
           participacion - lag(participacion) OVER w AS cambio_participacion,
           inflacion - lag(inflacion) OVER w         AS cambio_inflacion
    FROM mensual
    WINDOW w AS (PARTITION BY formato_id, medio_pago_id ORDER BY fecha_id)
)
SELECT formato, medio_pago,
       corr(participacion, inflacion)                    AS correlacion_niveles,
       corr(cambio_participacion, cambio_inflacion)      AS correlacion_diferencias,
       regr_slope(participacion, inflacion)              AS pp_por_punto_de_inflacion,
       count(*)                                          AS meses
FROM con_diferencias
GROUP BY formato_id, formato, medio_pago_id, medio_pago
ORDER BY formato_id, medio_pago_id
