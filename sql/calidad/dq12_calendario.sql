-- DQ12 | bloqueante | Evento del calendario comercial fuera del período o sin datos
SELECT periodo, NULL AS formato,
       evento || ': ' || CASE
           WHEN periodo NOT IN (SELECT periodo FROM dim_fecha) THEN 'mes fuera del período'
           WHEN verificado NOT IN ('si', 'verificar') OR verificado IS NULL
               THEN 'verificado debe ser «si» o «verificar»'
           ELSE 'falta el evento, el tipo o la fuente'
       END AS detalle
FROM stg_calendario
WHERE periodo NOT IN (SELECT periodo FROM dim_fecha)
   OR verificado IS NULL OR verificado NOT IN ('si', 'verificar')
   OR evento IS NULL OR tipo IS NULL OR fuente IS NULL
