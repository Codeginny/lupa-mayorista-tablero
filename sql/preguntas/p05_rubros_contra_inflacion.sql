-- P05 | ¿Qué rubros de alimentos le ganan a la inflación de alimentos? | GDN PO (pricing) · Carrefour · Cencosud
-- Aproximación: el INDEC no publica rubros a precios constantes, así que se deflacta el monto
-- corriente con el IPC de alimentos. Compara el último año móvil contra el anterior.
-- Es una estimación: cada rubro tiene su propia inflación, que puede ser distinta del promedio.
WITH ipc_anual AS (
    SELECT d.anio_movil, avg(i.ipc_alimentos) AS ipc_alimentos
    FROM hecho_ipc AS i JOIN dim_fecha AS d USING (fecha_id)
    GROUP BY ALL
),
rubro_anual AS (
    SELECT d.anio_movil, f.formato_id, f.nombre AS formato, r.rubro_id, r.nombre AS rubro,
           sum(h.ventas_corrientes) AS ventas_corrientes
    FROM hecho_ventas_rubro AS h
    JOIN dim_fecha AS d USING (fecha_id)
    JOIN dim_formato AS f USING (formato_id)
    JOIN dim_rubro AS r USING (rubro_id)
    WHERE r.grupo = 'Alimentos y bebidas'
    GROUP BY ALL
),
comparado AS (
    SELECT formato_id, formato, rubro_id, rubro,
           ventas_corrientes / lag(ventas_corrientes) OVER w - 1 AS var_corrientes,
           ipc_alimentos / lag(ipc_alimentos) OVER w - 1         AS var_ipc_alimentos,
           anio_movil
    FROM rubro_anual JOIN ipc_anual USING (anio_movil)
    WINDOW w AS (PARTITION BY formato_id, rubro_id ORDER BY anio_movil)
)
SELECT formato, rubro, var_corrientes, var_ipc_alimentos,
       (1 + var_corrientes) / (1 + var_ipc_alimentos) - 1 AS var_real_estimada,
       (1 + var_corrientes) / (1 + var_ipc_alimentos) > 1 AS le_gana
FROM comparado
WHERE anio_movil = (SELECT max(anio_movil) FROM dim_fecha)
ORDER BY formato_id, var_real_estimada DESC
