-- DQ11 | advertencia | Variación mensual negativa del IPC
-- Es posible pero rara: conviene confirmarla contra el informe del INDEC antes de usarla.
SELECT periodo, NULL AS formato,
       'IPC general ' || round(100 * ipc_general_var_mensual, 2) || ' %, alimentos '
       || round(100 * ipc_alimentos_var_mensual, 2) || ' %' AS detalle
FROM stg_ipc
WHERE ipc_general_var_mensual < 0 OR ipc_alimentos_var_mensual < 0
