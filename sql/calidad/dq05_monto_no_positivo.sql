-- DQ05 | bloqueante | Monto o índice negativo o en cero
WITH largo AS (
    UNPIVOT (SELECT periodo, formato, COLUMNS('^(ventas|indice|canal|pago|rubro)_') FROM stg_ventas)
    ON COLUMNS('^(ventas|indice|canal|pago|rubro)_') INTO NAME columna VALUE valor
)
SELECT periodo, formato, columna || ' = ' || valor AS detalle
FROM largo
WHERE valor <= 0
