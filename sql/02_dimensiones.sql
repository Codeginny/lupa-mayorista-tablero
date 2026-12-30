-- Dimensiones del modelo estrella. Salen de la configuración, no de los datos:
-- si un mes o un formato falta en los hechos, se nota en los controles.

CREATE OR REPLACE TABLE dim_fecha AS
WITH meses AS (
    SELECT CAST(mes AS DATE) AS periodo
    FROM generate_series(CAST($desde AS DATE), CAST($hasta AS DATE), INTERVAL 1 MONTH) AS t(mes)
)
SELECT
    year(periodo) * 100 + month(periodo)                         AS fecha_id,
    periodo,
    year(periodo)                                                AS anio,
    month(periodo)                                               AS mes,
    ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto',
     'septiembre', 'octubre', 'noviembre', 'diciembre'][month(periodo)] AS nombre_mes,
    ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic'][month(periodo)]
        || ' ' || year(periodo)                                  AS etiqueta,
    quarter(periodo)                                             AS trimestre,
    CASE WHEN month(periodo) <= 6 THEN 1 ELSE 2 END              AS semestre,
    -- Año móvil de noviembre a octubre: los 48 meses forman 4 períodos completos de 12.
    year(periodo) + CASE WHEN month(periodo) >= 11 THEN 1 ELSE 0 END AS anio_movil,
    'nov ' || (year(periodo) + CASE WHEN month(periodo) >= 11 THEN 0 ELSE -1 END)
        || ' – oct ' || (year(periodo) + CASE WHEN month(periodo) >= 11 THEN 1 ELSE 0 END)
                                                                 AS anio_movil_etiqueta
FROM meses
ORDER BY periodo;

CREATE OR REPLACE TABLE dim_formato AS
SELECT * FROM (VALUES
    (1, 'supermercado', 'Supermercados'),
    (2, 'mayorista',    'Autoservicios mayoristas')
) AS t(formato_id, formato, nombre);

-- El grupo replica el subtotal «alimentos y bebidas» del INDEC.
CREATE OR REPLACE TABLE dim_rubro AS
SELECT * FROM (VALUES
    ( 1, 'bebidas',             'Bebidas',                                       'Alimentos y bebidas'),
    ( 2, 'almacen',             'Almacén',                                       'Alimentos y bebidas'),
    ( 3, 'panaderia',           'Panadería',                                     'Alimentos y bebidas'),
    ( 4, 'lacteos',             'Lácteos',                                       'Alimentos y bebidas'),
    ( 5, 'carnes',              'Carnes',                                        'Alimentos y bebidas'),
    ( 6, 'verduleria_fruteria', 'Verdulería y frutería',                         'Alimentos y bebidas'),
    ( 7, 'rotiseria',           'Alimentos preparados y rotisería',              'Alimentos y bebidas'),
    ( 8, 'limpieza_perfumeria', 'Artículos de limpieza y perfumería',            'Otros rubros'),
    ( 9, 'indumentaria_hogar',  'Indumentaria, calzado y textiles para el hogar', 'Otros rubros'),
    (10, 'electronicos_hogar',  'Electrónicos y artículos para el hogar',        'Otros rubros'),
    (11, 'otros',               'Otros',                                         'Otros rubros')
) AS t(rubro_id, rubro, nombre, grupo);

CREATE OR REPLACE TABLE dim_medio_pago AS
SELECT * FROM (VALUES
    (1, 'efectivo', 'Efectivo',           'Efectivo'),
    (2, 'debito',   'Tarjeta de débito',  'Tarjeta'),
    (3, 'credito',  'Tarjeta de crédito', 'Tarjeta'),
    (4, 'otros',    'Otros medios',       'Otros')
) AS t(medio_pago_id, medio_pago, nombre, tipo);

CREATE OR REPLACE TABLE dim_canal AS
SELECT * FROM (VALUES
    (1, 'salon',  'Salón de ventas'),
    (2, 'online', 'Canales online')
) AS t(canal_id, canal, nombre);
