-- DQ02 | bloqueante | Formato que no está en dim_formato
SELECT periodo, formato, 'Formato desconocido: ' || coalesce(formato, 'vacío') AS detalle
FROM stg_ventas
WHERE formato IS NULL OR formato NOT IN (SELECT formato FROM dim_formato)
