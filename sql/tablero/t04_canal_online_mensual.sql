-- T04 | Participación del canal online por mes en supermercados, con los eventos de comercio electrónico | Canal y pagos
WITH eventos AS (
    SELECT fecha_id, string_agg(evento, ', ' ORDER BY evento) AS evento
    FROM calendario_comercial
    WHERE tipo = 'Comercio electrónico'
    GROUP BY fecha_id
)
SELECT d.periodo           AS "Período",
       d.etiqueta          AS "Mes",
       d.anio_movil_etiqueta AS "Año móvil",
       sum(h.ventas_corrientes) FILTER (WHERE c.canal = 'online') / sum(h.ventas_corrientes)
                           AS "Participación online",
       coalesce(e.evento, 'Sin evento') AS "Evento de comercio electrónico"
FROM hecho_ventas_canal AS h
JOIN dim_fecha AS d USING (fecha_id)
JOIN dim_canal AS c USING (canal_id)
LEFT JOIN eventos AS e USING (fecha_id)
GROUP BY d.periodo, d.etiqueta, d.anio_movil_etiqueta, e.evento
ORDER BY d.periodo
