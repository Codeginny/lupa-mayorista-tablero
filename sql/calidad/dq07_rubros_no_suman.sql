-- DQ07 | bloqueante | Los rubros no suman las ventas a precios corrientes
-- Rotisería vale 0 para los mayoristas, que no publican ese rubro. Tolerancia: 0,01 millones.
WITH suma AS (
    SELECT periodo, formato, ventas_corrientes,
           rubro_bebidas + rubro_almacen + rubro_panaderia + rubro_lacteos + rubro_carnes
           + rubro_verduleria_fruteria + coalesce(rubro_rotiseria, 0) + rubro_limpieza_perfumeria
           + rubro_indumentaria_hogar + rubro_electronicos_hogar + rubro_otros AS rubros
    FROM stg_ventas
)
SELECT periodo, formato, 'Diferencia de ' || round(rubros - ventas_corrientes, 3) || ' millones'
FROM suma
WHERE abs(rubros - ventas_corrientes) > 0.01
