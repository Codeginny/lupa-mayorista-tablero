-- DQ09 | advertencia | Salto de más de 15 % contra el mes anterior en la serie desestacionalizada
-- Sin estacionalidad, un salto así es raro: puede ser un error de carga o un hecho real a explicar.
WITH serie AS (
    SELECT periodo, formato, indice_desestacionalizado AS indice,
           lag(indice_desestacionalizado) OVER (PARTITION BY formato ORDER BY periodo) AS anterior
    FROM stg_ventas
)
SELECT periodo, formato,
       'Variación de ' || round(100 * (indice / anterior - 1), 1) || ' %' AS detalle
FROM serie
WHERE abs(indice / anterior - 1) > 0.15
