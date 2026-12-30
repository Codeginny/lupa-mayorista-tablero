-- T06 | Calendario comercial con fuente y marca de verificado | Canal y pagos
SELECT d.periodo  AS "Período",
       d.etiqueta AS "Mes",
       c.evento   AS "Evento",
       c.tipo     AS "Tipo",
       c.detalle  AS "Detalle",
       c.fuente   AS "Fuente",
       CASE WHEN c.verificado THEN 'Sí' ELSE 'A verificar' END AS "Verificado"
FROM calendario_comercial AS c
JOIN dim_fecha AS d USING (fecha_id)
ORDER BY d.periodo, c.evento
