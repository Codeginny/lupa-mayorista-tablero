-- DQ06 | bloqueante | Los medios de pago no suman las ventas a precios corrientes
-- Tolerancia: 0,01 millones (10.000 pesos), por el redondeo a tres decimales.
SELECT periodo, formato,
       'Diferencia de ' || round(pago_efectivo + pago_debito + pago_credito + pago_otros
                                 - ventas_corrientes, 3) || ' millones' AS detalle
FROM stg_ventas
WHERE abs(pago_efectivo + pago_debito + pago_credito + pago_otros - ventas_corrientes) > 0.01
