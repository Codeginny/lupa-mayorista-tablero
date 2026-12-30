-- T02 | Ventas por rubro, mes y formato, con su participación en el mes | Rubros
SELECT d.periodo           AS "Período",
       d.etiqueta          AS "Mes",
       d.anio_movil_etiqueta AS "Año móvil",
       f.nombre            AS "Formato",
       r.nombre            AS "Rubro",
       r.grupo             AS "Grupo",
       h.ventas_corrientes AS "Ventas corrientes (millones de $)",
       h.ventas_corrientes
           / sum(h.ventas_corrientes) OVER (PARTITION BY h.fecha_id, h.formato_id)
                           AS "Participación en el mes"
FROM hecho_ventas_rubro AS h
JOIN dim_fecha AS d USING (fecha_id)
JOIN dim_formato AS f USING (formato_id)
JOIN dim_rubro AS r USING (rubro_id)
ORDER BY d.periodo, f.formato_id, r.rubro_id
