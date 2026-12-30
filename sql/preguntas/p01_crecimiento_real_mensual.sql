-- P01 | ¿Las ventas crecen de verdad o es la inflación? (variación interanual mes a mes) | Todas
-- Subconsulta con LAG(12): compara cada mes con el mismo mes del año anterior.
-- Los primeros 12 meses no tienen contra qué compararse y quedan afuera.
SELECT periodo, etiqueta, formato, var_corrientes, var_constantes, ipc_general_var_interanual
FROM (
    SELECT d.periodo, d.etiqueta, f.nombre AS formato, f.formato_id,
           v.ventas_corrientes
               / lag(v.ventas_corrientes, 12) OVER w - 1   AS var_corrientes,
           v.ventas_constantes
               / lag(v.ventas_constantes, 12) OVER w - 1   AS var_constantes,
           i.ipc_general_var_interanual
    FROM hecho_ventas AS v
    JOIN dim_fecha AS d USING (fecha_id)
    JOIN dim_formato AS f USING (formato_id)
    JOIN hecho_ipc AS i USING (fecha_id)
    WINDOW w AS (PARTITION BY v.formato_id ORDER BY v.fecha_id)
) AS interanual
WHERE var_constantes IS NOT NULL
ORDER BY periodo, formato_id
