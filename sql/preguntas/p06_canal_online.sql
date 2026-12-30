-- P06 | ¿Cuánto pesa el canal online en los supermercados y sube con Hot Sale y CyberMonday? | Southbay · OLIVER · ML Marketing
-- Participación mensual del canal online, su promedio por año móvil, el ranking de los meses más
-- altos y un LEFT JOIN al calendario para marcar los meses con eventos de comercio electrónico.
-- Sólo supermercados: el INDEC no publica el canal de los mayoristas desde agosto de 2022.
WITH mensual AS (
    SELECT d.fecha_id, d.periodo, d.etiqueta, d.anio_movil, d.anio_movil_etiqueta,
           sum(h.ventas_corrientes) FILTER (WHERE c.canal = 'online') / sum(h.ventas_corrientes)
               AS participacion_online
    FROM hecho_ventas_canal AS h
    JOIN dim_fecha AS d USING (fecha_id)
    JOIN dim_canal AS c USING (canal_id)
    GROUP BY d.fecha_id, d.periodo, d.etiqueta, d.anio_movil, d.anio_movil_etiqueta
),
eventos AS (
    SELECT fecha_id, string_agg(evento, ', ' ORDER BY evento) AS evento_ecommerce
    FROM calendario_comercial
    WHERE tipo = 'Comercio electrónico'
    GROUP BY fecha_id
)
SELECT periodo, etiqueta, anio_movil_etiqueta, participacion_online,
       avg(participacion_online) OVER (PARTITION BY anio_movil) AS promedio_anio_movil,
       rank() OVER (ORDER BY participacion_online DESC)         AS puesto,
       coalesce(evento_ecommerce, '')                           AS evento_ecommerce
FROM mensual
LEFT JOIN eventos USING (fecha_id)
ORDER BY periodo
