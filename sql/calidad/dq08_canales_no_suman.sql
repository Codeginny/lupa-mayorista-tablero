-- DQ08 | bloqueante | Salón y online no suman las ventas a precios corrientes
SELECT periodo, formato,
       'Diferencia de ' || round(canal_salon + canal_online - ventas_corrientes, 3) || ' millones'
FROM stg_ventas
WHERE abs(canal_salon + canal_online - ventas_corrientes) > 0.01
