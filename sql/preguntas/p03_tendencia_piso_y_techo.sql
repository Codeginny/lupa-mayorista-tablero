-- P03 | ¿Dónde están el piso y el techo del consumo en estos cuatro años? | Carrefour · GDN Data Insights
-- Serie desestacionalizada con promedio móvil de 3 meses y RANK para marcar el piso y el techo.
WITH serie AS (
    SELECT d.periodo, d.etiqueta, f.formato_id, f.nombre AS formato,
           v.indice_desestacionalizado,
           avg(v.indice_desestacionalizado) OVER (
               PARTITION BY v.formato_id ORDER BY v.fecha_id
               ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)   AS promedio_movil_3m,
           rank() OVER (PARTITION BY v.formato_id ORDER BY v.indice_desestacionalizado)      AS puesto_desde_abajo,
           rank() OVER (PARTITION BY v.formato_id ORDER BY v.indice_desestacionalizado DESC) AS puesto_desde_arriba
    FROM hecho_ventas AS v
    JOIN dim_fecha AS d USING (fecha_id)
    JOIN dim_formato AS f USING (formato_id)
)
SELECT periodo, etiqueta, formato, indice_desestacionalizado, promedio_movil_3m,
       CASE WHEN puesto_desde_abajo = 1 THEN 'piso'
            WHEN puesto_desde_arriba = 1 THEN 'techo' END AS marca,
       indice_desestacionalizado
           / min(indice_desestacionalizado) OVER (PARTITION BY formato_id) - 1 AS sobre_el_piso
FROM serie
ORDER BY periodo, formato_id
