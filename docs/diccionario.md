# Diccionario de datos

Los dos archivos de `data/limpio/` salen de `python -m lupa.limpiar` a partir de los CSV de `data/crudo/`. La fuente, la fecha de descarga y el hash de cada CSV crudo están en `data/crudo/fuentes.json`.

**Período:** noviembre de 2022 a octubre de 2026 (48 meses). Octubre de 2026 es el último mes publicado en los dos formatos.
**Montos:** millones de pesos. El INDEC publica las aperturas por canal, medio de pago y rubro en miles de pesos, y acá se pasan a millones para que todo use la misma unidad.

## `ventas.csv` — 96 filas (48 meses × 2 formatos)

Hay una fila por mes y por formato.

| Columna | Qué es | Unidad |
|---|---|---|
| `periodo` | Primer día del mes | Fecha (AAAA-MM-DD) |
| `formato` | `supermercado` o `mayorista` (autoservicio mayorista) | Texto |
| `ventas_corrientes` | Ventas totales a precios corrientes, sin quitar la inflación | Millones de pesos |
| `ventas_constantes` | Ventas totales a precios constantes, sin el efecto de la inflación | Millones de pesos, base 2017 |
| `indice_original` | Serie a precios constantes en índice | Índice, 2017 = 100 |
| `indice_desestacionalizado` | La misma serie sin el efecto estacional (diciembre, aguinaldo) | Índice, 2017 = 100 |
| `indice_tendencia_ciclo` | La misma serie suavizada: muestra la tendencia | Índice, 2017 = 100 |
| `canal_salon` | Ventas en el salón de ventas | Millones de pesos corrientes |
| `canal_online` | Ventas por canales online | Millones de pesos corrientes |
| `pago_efectivo` | Ventas pagadas en efectivo | Millones de pesos corrientes |
| `pago_debito` | Ventas pagadas con tarjeta de débito | Millones de pesos corrientes |
| `pago_credito` | Ventas pagadas con tarjeta de crédito | Millones de pesos corrientes |
| `pago_otros` | Ventas pagadas con otros medios | Millones de pesos corrientes |
| `rubro_bebidas` | Bebidas | Millones de pesos corrientes |
| `rubro_almacen` | Almacén | Millones de pesos corrientes |
| `rubro_panaderia` | Panadería | Millones de pesos corrientes |
| `rubro_lacteos` | Lácteos | Millones de pesos corrientes |
| `rubro_carnes` | Carnes | Millones de pesos corrientes |
| `rubro_verduleria_fruteria` | Verdulería y frutería | Millones de pesos corrientes |
| `rubro_rotiseria` | Alimentos preparados y rotisería | Millones de pesos corrientes |
| `rubro_limpieza_perfumeria` | Artículos de limpieza y perfumería | Millones de pesos corrientes |
| `rubro_indumentaria_hogar` | Indumentaria, calzado y textiles para el hogar | Millones de pesos corrientes |
| `rubro_electronicos_hogar` | Electrónicos y artículos para el hogar | Millones de pesos corrientes |
| `rubro_otros` | Otros | Millones de pesos corrientes |

### Lo que hay que saber antes de analizar

- **Los canales, los medios de pago y los rubros suman las ventas a precios corrientes.** Con la descarga del 29/12/2026 la diferencia en el crudo es menor a un centavo. Al redondear a tres decimales puede quedar una diferencia de unos pocos miles de pesos por mes.
- **Sólo el total tiene versión a precios constantes.** Los canales, los medios de pago y los rubros vienen a precios corrientes. Con ellos se analiza la **participación** (qué porcentaje del mes representan) y no el crecimiento real. Comparar sus montos entre años muestra sobre todo la inflación.
- **`canal_salon` y `canal_online` están vacíos para los mayoristas.** El INDEC dejó de publicar esa apertura en agosto de 2022.
- **`rubro_rotiseria` está vacío para los mayoristas.** Esa encuesta no tiene el rubro.
- **El INDEC revisa meses ya publicados.** Si se vuelve a descargar, los últimos meses pueden cambiar un poco. Por eso el repo guarda la copia usada.

## `ipc.csv` — 48 filas

Hay una fila por mes. Las variaciones se calculan con los meses anteriores al recorte, así que noviembre de 2022 también tiene variación interanual.

| Columna | Qué es | Unidad |
|---|---|---|
| `periodo` | Primer día del mes | Fecha (AAAA-MM-DD) |
| `ipc_general` | IPC nacional, nivel general | Índice, diciembre 2016 = 100 |
| `ipc_alimentos` | IPC nacional, alimentos y bebidas no alcohólicas | Índice, diciembre 2016 = 100 |
| `ipc_general_var_mensual` | Variación contra el mes anterior | Fracción (0,05 = 5 %) |
| `ipc_general_var_interanual` | Variación contra el mismo mes del año anterior | Fracción |
| `ipc_alimentos_var_mensual` | Variación contra el mes anterior | Fracción |
| `ipc_alimentos_var_interanual` | Variación contra el mismo mes del año anterior | Fracción |

## `data/manual/calendario_comercial.csv` — 32 filas

Lo armé a mano. Hay una fila por evento y por mes, porque los datos del INDEC son mensuales y alcanza con saber en qué mes cae cada evento.

| Columna | Qué es | Unidad |
|---|---|---|
| `periodo` | Primer día del mes del evento | Fecha (AAAA-MM-DD) |
| `evento` | Aguinaldo, Fiestas de fin de año, Día del Padre, Día del Niño, Día de la Madre, Hot Sale o CyberMonday | Texto |
| `tipo` | Ingresos, Fecha comercial o Comercio electrónico | Texto |
| `detalle` | Fechas exactas cuando se conocen | Texto |
| `fuente` | Norma, costumbre o nota de prensa que da la fecha | Texto |
| `verificado` | `si` si la fecha está confirmada con una fuente; `verificar` si falta confirmarla | Texto |

Las fechas de Hot Sale 2025 y 2026 y de CyberMonday 2024 y 2025 están confirmadas con notas de prensa que citan a la CACE. Las de Hot Sale 2023 y 2024 y de CyberMonday 2022 y 2023 quedan como `verificar`: el mes es el habitual, pero no encontré la fecha exacta. El aguinaldo sale de la Ley 23.041 y el Decreto 1078/84.

## Fuentes

| Dataset | Página |
|---|---|
| Ventas en supermercados (INDEC) | https://datos.gob.ar/dataset/ventas-en-supermercados |
| Ventas en autoservicios mayoristas (INDEC) | https://datos.gob.ar/dataset/ventas-en-autoservicios-mayoristas |
| Índice de Precios al Consumidor, base diciembre 2016 (INDEC) | https://datos.gob.ar/dataset/indice-de-precios-al-consumidor-nacional-ipc-base-diciembre-2016 |

Licencia de los datos: Creative Commons Attribution 4.0.
