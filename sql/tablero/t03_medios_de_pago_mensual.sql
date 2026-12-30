-- T03 | Ventas por medio de pago, mes y formato, con su participación en el mes | Canal y pagos
SELECT d.periodo           AS "Período",
       d.etiqueta          AS "Mes",
       d.anio_movil_etiqueta AS "Año móvil",
       f.nombre            AS "Formato",
       m.nombre            AS "Medio de pago",
       m.tipo              AS "Tipo",
       h.ventas_corrientes AS "Ventas corrientes (millones de $)",
       h.ventas_corrientes
           / sum(h.ventas_corrientes) OVER (PARTITION BY h.fecha_id, h.formato_id)
                           AS "Participación en el mes"
FROM hecho_ventas_medio_pago AS h
JOIN dim_fecha AS d USING (fecha_id)
JOIN dim_formato AS f USING (formato_id)
JOIN dim_medio_pago AS m USING (medio_pago_id)
ORDER BY d.periodo, f.formato_id, m.medio_pago_id
