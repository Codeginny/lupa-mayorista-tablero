-- Staging: los CSV limpios tal cual, para controlarlos antes de armar el modelo.

CREATE OR REPLACE TABLE stg_ventas AS
SELECT * FROM read_csv($ventas, header = true);

CREATE OR REPLACE TABLE stg_ipc AS
SELECT * FROM read_csv($ipc, header = true);

CREATE OR REPLACE TABLE stg_calendario AS
SELECT * FROM read_csv($calendario, header = true);
