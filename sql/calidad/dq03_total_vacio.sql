-- DQ03 | bloqueante | Total del mes vacío (ventas o índices)
SELECT periodo, formato,
       'Vacío: ' || concat_ws(', ',
           CASE WHEN ventas_corrientes IS NULL THEN 'ventas_corrientes' END,
           CASE WHEN ventas_constantes IS NULL THEN 'ventas_constantes' END,
           CASE WHEN indice_original IS NULL THEN 'indice_original' END,
           CASE WHEN indice_desestacionalizado IS NULL THEN 'indice_desestacionalizado' END,
           CASE WHEN indice_tendencia_ciclo IS NULL THEN 'indice_tendencia_ciclo' END) AS detalle
FROM stg_ventas
WHERE ventas_corrientes IS NULL OR ventas_constantes IS NULL OR indice_original IS NULL
   OR indice_desestacionalizado IS NULL OR indice_tendencia_ciclo IS NULL
