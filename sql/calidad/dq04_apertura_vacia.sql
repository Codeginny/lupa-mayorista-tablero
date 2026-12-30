-- DQ04 | bloqueante | Apertura vacía donde el INDEC sí publica
-- Los mayoristas no tienen canal desde agosto de 2022 ni rubro de rotisería: esos vacíos son esperados.
WITH largo AS (
    SELECT *
    FROM (SELECT periodo, formato, COLUMNS('^(canal|pago|rubro)_') FROM stg_ventas)
    UNPIVOT INCLUDE NULLS (valor FOR columna IN (COLUMNS('^(canal|pago|rubro)_')))
)
SELECT periodo, formato, 'Vacía: ' || columna AS detalle
FROM largo
WHERE valor IS NULL
  AND NOT (formato = 'mayorista' AND columna IN ('canal_salon', 'canal_online', 'rubro_rotiseria'))
