-- DQ01 | bloqueante | Mes faltante, repetido o fuera del período en ventas
SELECT d.periodo, fm.formato,
       'Aparece ' || count(v.periodo) || ' veces; se espera 1' AS detalle
FROM dim_fecha AS d
CROSS JOIN dim_formato AS fm
LEFT JOIN stg_ventas AS v ON v.periodo = d.periodo AND v.formato = fm.formato
GROUP BY d.periodo, fm.formato
HAVING count(v.periodo) <> 1
UNION ALL
SELECT periodo, formato, 'Mes fuera del período del tablero'
FROM stg_ventas
WHERE periodo NOT IN (SELECT periodo FROM dim_fecha)
