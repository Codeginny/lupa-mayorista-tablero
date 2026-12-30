# Lupa Mayorista · Tablero de supermercados y mayoristas

Tablero que responde cómo se compra en los supermercados y autoservicios mayoristas de Argentina: si las ventas crecen de verdad o es inflación, qué rubros ganan lugar, cuánto pesa el canal online y cómo cambia el mix de medios de pago. Usa **datos reales y públicos del INDEC**, en pesos, de noviembre de 2022 a octubre de 2026.

## Estado

- [x] Descarga de las fuentes con registro de fecha, hash y rango
- [x] Recorte a 48 meses, nombres en español y montos en millones de pesos
- [x] Diccionario de datos
- [x] Modelo estrella en DuckDB
- [x] 11 controles de calidad del dato, con errores sembrados en los tests
- [x] Calendario comercial con fuentes
- [x] 10 preguntas de negocio en SQL, con hallazgos
- [x] Tablas planas y diseño del tablero
- [ ] Tablero publicado en Looker Studio
- [ ] Hallazgos y reporte automático en Excel
- [ ] Backlog, métricas y documentación funcional

## Datos

| Archivo | Filas | Contenido |
|---|---|---|
| `data/limpio/ventas.csv` | 96 | 48 meses × 2 formatos (supermercado y mayorista): ventas a precios corrientes y constantes, canal, medio de pago y 11 rubros |
| `data/limpio/ipc.csv` | 48 | IPC nacional general y de alimentos, con variación mensual e interanual |
| `data/crudo/*.csv` | — | Copia exacta de lo descargado de datos.gob.ar |
| `data/crudo/fuentes.json` | — | Fuente, licencia, fecha de descarga, hash y rango de cada CSV crudo |
| `data/manual/calendario_comercial.csv` | 32 | Eventos comerciales por mes, con fuente y marca de verificado |
| `data/resultados/*.csv` | — | Resultado de cada pregunta de negocio |
| `data/tablero/*.csv` | — | Tablas planas con nombres legibles que lee Looker Studio |

Cada columna está explicada en el [diccionario de datos](docs/diccionario.md), junto con lo que hay que saber antes de analizar. Lo principal:

- Sólo el total de ventas tiene versión a precios constantes. Los canales, los medios de pago y los rubros se analizan como participación.
- Los mayoristas no tienen apertura por canal (salón u online) desde agosto de 2022, ni rubro de rotisería.

## Modelo y calidad del dato

`python -m lupa.modelo` arma `data/lupa.duckdb` con un modelo estrella en SQL: 5 dimensiones (fecha, formato, rubro, medio de pago y canal) y 5 tablas de hechos que las comparten, más el calendario comercial. Antes de armar los hechos corren 12 controles de calidad. Si uno bloqueante encuentra errores, el modelo no se arma. Con los datos actuales dan 0 errores.

El esquema, las tablas y los controles están en [docs/modelo.md](docs/modelo.md). El SQL está en [`sql/`](sql).

## Qué dicen los datos

Diez preguntas en SQL, cada una pensada para un tipo de empresa. El detalle, con el SQL, los números y qué haría con cada resultado, está en [docs/preguntas.md](docs/preguntas.md). Lo principal:

- **Las ventas no crecen: es la inflación.** A precios constantes, en cuatro años los supermercados venden 12,1 % menos y los mayoristas 22,6 % menos. El piso es ahora (septiembre y octubre de 2026) y el techo fue octubre de 2023.
- **No hay pase al mayorista.** Su participación en las ventas de los dos formatos bajó del 15,0 % al 13,5 %.
- **El efectivo cae y crecen el crédito y los «otros medios».** En los mayoristas, «otros» ya es el primer medio de pago (32,9 %).
- **El canal online pesa 3,1 % y no crece solo.** Sube en los meses de Hot Sale y CyberMonday: 7 de los 8 meses con más ventas online son meses de esos eventos.
- **La carne gana lugar en la canasta** y es el único rubro de alimentos que le gana a la inflación de alimentos.
- **La inflación del mes no mueve el mix de pagos.** La correlación que aparece en niveles desaparece mes a mes: es una tendencia compartida.

## Tablero

Cuatro páginas en Looker Studio: Resumen, Rubros, Canal y pagos, y Supermercado contra mayorista. Los datos llegan sin carga manual: GitHub → Google Sheets (`IMPORTDATA`) → Looker Studio. El diseño de cada página y la guía de armado están en [docs/tablero.md](docs/tablero.md).

Fuentes: [Ventas en supermercados](https://datos.gob.ar/dataset/ventas-en-supermercados), [Ventas en autoservicios mayoristas](https://datos.gob.ar/dataset/ventas-en-autoservicios-mayoristas) e [IPC base diciembre 2016](https://datos.gob.ar/dataset/indice-de-precios-al-consumidor-nacional-ipc-base-diciembre-2016), todas del INDEC, con licencia Creative Commons Attribution 4.0.

## Cómo correrlo

```bash
python3 -m venv .venv
.venv/bin/pip install -e '.[dev]'
.venv/bin/python -m lupa.descargar   # opcional: vuelve a bajar los CSV del INDEC
.venv/bin/python -m lupa.limpiar
.venv/bin/python -m lupa.modelo
.venv/bin/python -m lupa.preguntas
.venv/bin/pytest
```

`lupa.descargar` pisa la copia guardada. Como el INDEC revisa meses ya publicados, los números pueden cambiar un poco respecto de la descarga del 29/12/2026.

---

Copyright © 2026 [CodeGinny](https://github.com/Codeginny). All rights reserved.
