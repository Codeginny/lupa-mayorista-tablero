-- P08 | ¿La gente pasa del supermercado al mayorista? | GDN · Carrefour · Cencosud
-- Participación del mayorista en las ventas de los dos formatos juntos, a precios constantes
-- y corrientes, por año móvil. Si sube, el mayorista le gana lugar al supermercado.
SELECT d.anio_movil_etiqueta,
       sum(v.ventas_constantes) FILTER (WHERE f.formato = 'mayorista') / sum(v.ventas_constantes)
           AS participacion_mayorista_constantes,
       sum(v.ventas_corrientes) FILTER (WHERE f.formato = 'mayorista') / sum(v.ventas_corrientes)
           AS participacion_mayorista_corrientes
FROM hecho_ventas AS v
JOIN dim_fecha AS d USING (fecha_id)
JOIN dim_formato AS f USING (formato_id)
GROUP BY d.anio_movil, d.anio_movil_etiqueta
ORDER BY d.anio_movil
