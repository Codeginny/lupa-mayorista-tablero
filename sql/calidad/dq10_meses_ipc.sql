-- DQ10 | bloqueante | Mes faltante, repetido o vacío en el IPC
SELECT d.periodo, NULL AS formato,
       'Aparece ' || count(i.periodo) || ' veces; se espera 1' AS detalle
FROM dim_fecha AS d
LEFT JOIN stg_ipc AS i USING (periodo)
GROUP BY d.periodo
HAVING count(i.periodo) <> 1
UNION ALL
SELECT periodo, NULL, 'Índice o variación vacía'
FROM stg_ipc
WHERE ipc_general IS NULL OR ipc_alimentos IS NULL
   OR ipc_general_var_mensual IS NULL OR ipc_general_var_interanual IS NULL
   OR ipc_alimentos_var_mensual IS NULL OR ipc_alimentos_var_interanual IS NULL
