-- P04 | ¿Qué rubros ganan y pierden lugar en la canasta? | GDN PO y Analista Funcional (compras y pricing) · Carrefour
-- Participación de cada rubro sobre el total del formato por año móvil, cambio en puntos
-- porcentuales entre el primer y el último año, y RANK de ganadores dentro de cada formato.
WITH participacion AS (
    SELECT d.anio_movil, f.formato_id, f.nombre AS formato, r.rubro_id, r.nombre AS rubro, r.grupo,
           sum(h.ventas_corrientes)
               / sum(sum(h.ventas_corrientes)) OVER (PARTITION BY d.anio_movil, f.formato_id)
               AS participacion
    FROM hecho_ventas_rubro AS h
    JOIN dim_fecha AS d USING (fecha_id)
    JOIN dim_formato AS f USING (formato_id)
    JOIN dim_rubro AS r USING (rubro_id)
    GROUP BY d.anio_movil, f.formato_id, f.nombre, r.rubro_id, r.nombre, r.grupo
),
extremos AS (
    SELECT formato_id, formato, rubro_id, rubro, grupo,
           max(participacion) FILTER (WHERE anio_movil = (SELECT min(anio_movil) FROM dim_fecha))
               AS participacion_inicial,
           max(participacion) FILTER (WHERE anio_movil = (SELECT max(anio_movil) FROM dim_fecha))
               AS participacion_final
    FROM participacion
    GROUP BY formato_id, formato, rubro_id, rubro, grupo
)
SELECT formato, rubro, grupo, participacion_inicial, participacion_final,
       100 * (participacion_final - participacion_inicial) AS cambio_pp,
       rank() OVER (PARTITION BY formato_id
                    ORDER BY participacion_final - participacion_inicial DESC) AS puesto
FROM extremos
ORDER BY formato_id, puesto
