# Tablero en Looker Studio

El tablero lee las tablas de `data/tablero/`, que salen de [`sql/tablero/`](../sql/tablero) con `python -m lupa.preguntas`. Son tablas planas, con una fila por mes y nombres de columna legibles, para que Looker Studio no tenga que unir ni transformar nada.

Los colores son los de la identidad de Lupa Mayorista: violeta `#6A2C8E` y amarillo `#FFD100`, con tipografía Plus Jakarta Sans. La paleta de los gráficos (abajo) pasó el control de contraste y de daltonismo.

## Cómo llegan los datos

```
GitHub (data/tablero/*.csv) → Google Sheets (IMPORTDATA) → Looker Studio
```

Google Sheets importa cada CSV desde GitHub con `IMPORTDATA`, y Looker Studio lee las pestañas de esa planilla. Cuando se suben datos nuevos al repo, la planilla los vuelve a traer sola y el tablero se actualiza sin cargar archivos a mano.

| Pestaña | Archivo | Filas | Páginas |
|---|---|---|---|
| `ventas` | `t01_ventas_mensual.csv` | 96 | Resumen · Supermercado contra mayorista |
| `rubros` | `t02_rubros_mensual.csv` | 1.008 | Rubros |
| `pagos` | `t03_medios_de_pago_mensual.csv` | 384 | Canal y pagos |
| `online` | `t04_canal_online_mensual.csv` | 48 | Canal y pagos |
| `anual` | `t05_resumen_anual.csv` | 8 | Resumen · Supermercado contra mayorista |
| `calendario` | `t06_calendario_comercial.csv` | 32 | Canal y pagos |

## Las páginas

Lienzo de 1200 px de ancho, fondo `#FAFAF7` y gráficos sobre `#FFFFFF` con borde de 1 px `#E4E1EA`. Arriba de cada página va una barra violeta `#6A2C8E` con el logo, el título y los controles de fecha y formato. Abajo va la fuente: «Fuente: INDEC, vía datos.gob.ar. Descarga del 29/12/2026».

### 1. Resumen: «¿Crecen las ventas o es la inflación?»

| Bloque | Gráfico | Datos | Detalle |
|---|---|---|---|
| Cuatro tarjetas | Scorecard | `anual` filtrado al último año móvil | Variación real acumulada de cada formato (−12,1 % y −22,6 %), participación del mayorista (13,5 %) y participación online (3,1 %, de `online`) |
| Tendencia | Serie temporal, una línea por formato | `ventas`: Período × Promedio móvil 3 meses | Supermercados `#7E43A8`, mayoristas `#B98100`. Etiqueta directa en el último punto. Anotación en el techo (oct 2023) |
| Corrientes contra reales | Serie temporal, dos líneas | `ventas`: Período × variación interanual corriente y real, con filtro de formato | El mismo eje en %. Real en violeta, corriente en gris `#8C8794` |
| Hallazgos | Texto sobre `#F4ECF8` | — | Tres frases de [preguntas.md](preguntas.md): no crecen, el piso es ahora, no hay pase al mayorista |

### 2. Rubros: «¿Qué gana lugar en la canasta?»

| Bloque | Gráfico | Datos | Detalle |
|---|---|---|---|
| Cambio de participación | Barras horizontales | `data/resultados/p04_participacion_rubros.csv` o un campo calculado sobre `rubros` | Ordenadas por cambio en pp. Violeta si gana y gris si pierde, con el signo en la etiqueta |
| Participación por año | Columnas 100 % apiladas | `rubros`: Año móvil × Participación, desglose por Grupo | Dos colores: alimentos y bebidas en violeta y otros rubros en ámbar |
| Detalle | Tabla con barras | `rubros`: Rubro × Participación promedio, con filtro de año móvil | Para consultar el número exacto |
| Aviso | Texto | — | «Participación a precios corrientes: que un rubro gane lugar puede ser precio y no volumen» |

### 3. Canal y pagos: «¿Cómo y por dónde se paga?»

| Bloque | Gráfico | Datos | Detalle |
|---|---|---|---|
| Mix de pagos | Columnas 100 % apiladas, una por año móvil, con filtro de formato | `pagos`: Año móvil × Participación, desglose por Medio de pago | Efectivo `#7E43A8`, débito `#B98100`, crédito `#2F7FC1`, otros `#D4507A`, en ese orden fijo. 2 px de separación entre segmentos |
| Online por mes | Columnas | `online`: Período × Participación online, desglose por Evento | Meses con Hot Sale o CyberMonday en violeta y el resto en gris. Línea de referencia en el promedio |
| Calendario | Tabla | `calendario` | Evento, mes, detalle y columna «Verificado» |

### 4. Supermercado contra mayorista: «¿Hay pase al mayorista?»

| Bloque | Gráfico | Datos | Detalle |
|---|---|---|---|
| Participación del mayorista | Columnas | `anual`: Año móvil × Participación real, filtrado a mayoristas | De 15,0 % a 13,5 % |
| Variación interanual real | Serie temporal, una línea por formato | `ventas`: Período × Variación interanual real | Línea de referencia en 0 % |
| Ventas reales por año | Tabla | `anual` | Ventas constantes, variación contra el año anterior y acumulada |

### Reglas de los gráficos

- **Un solo eje por gráfico.** La inflación no va con doble eje: se compara en porcentaje sobre el mismo eje, o en su propio gráfico.
- **Leyenda siempre que haya dos series o más**, arriba a la derecha. Etiquetas de datos sólo en el último punto o en la barra destacada.
- **Porcentajes con un decimal**, montos en millones con separador de miles y fechas como «nov 2022». Las tablas no traen esa etiqueta: Sheets la leería a veces como fecha y a veces como texto. Se arma en Looker con el formato de `Período`.
- **El color sigue a la entidad:** Supermercados siempre violeta y Autoservicios mayoristas siempre ámbar, en todas las páginas.

## Cómo armarlo

### 1. La planilla (10 minutos)

1. Crear una planilla en Google Sheets llamada **Lupa Mayorista · datos del tablero**.
2. En **Archivo → Configuración**, poner la configuración regional en **Estados Unidos**. Los CSV usan punto decimal; con la configuración de Argentina, Sheets leería mal los números.
3. Crear las seis pestañas de la tabla de arriba y en la celda A1 de cada una escribir:

   ```
   =IMPORTDATA("https://raw.githubusercontent.com/Codeginny/lupa-mayorista-tablero/main/data/tablero/t01_ventas_mensual.csv")
   ```

   (cambiando el nombre del archivo en cada pestaña). El repo tiene que ser público para que `IMPORTDATA` lo pueda leer.
4. Arriba aparece el aviso «Algunas fórmulas intentan enviar y recibir datos de terceros»: tocar **Permitir acceso**.
5. En cada pestaña con `Período`, seleccionar la columna A y elegir **Formato → Número → Fecha**. Sheets importa la fecha como número de serie (44866) y Looker Studio la tomaría como número.

### 2. Las fuentes de datos (15 minutos)

1. En [lookerstudio.google.com](https://lookerstudio.google.com), ir a **Crear → Fuente de datos → Hojas de cálculo de Google** y elegir la planilla y la pestaña. Dejar marcada «Usar la primera fila como encabezados». Repetir con cada pestaña.
2. En cada fuente, revisar los tipos:
   - `Período`: **Fecha** (año, mes y día).
   - Columnas de variación, inflación y participación: **Número → Porcentaje**.
   - Montos: **Número**. Índices: **Número** con un decimal.

### 3. El reporte (medio día)

1. **Crear → Informe**, agregar las seis fuentes y en **Tema y diseño** poner el tamaño del lienzo en 1200 px de ancho.
2. **Tema → Personalizar:** fuente Plus Jakarta Sans, fondo `#FAFAF7`, componentes con fondo `#FFFFFF` y borde `#E4E1EA` de 1 px con radio de 8 px, y la paleta de gráficos `#7E43A8, #B98100, #2F7FC1, #D4507A`.
3. Armar la página 1 completa, incluida la barra superior con el logo, y duplicarla para las otras tres. Así la barra y los controles quedan iguales.
4. En cada gráfico con formato, fijar el color por valor de dimensión (**Estilo → Colores por valor de dimensión**). Así Supermercados no cambia de color cuando se filtra.
5. **Compartir → Cualquier persona con el vínculo puede ver**, y **Archivo → Insertar informe** para obtener el iframe del portfolio.

### 4. Antes de publicar

- [ ] Los totales de las tarjetas coinciden con [preguntas.md](preguntas.md).
- [ ] Ningún gráfico tiene doble eje.
- [ ] Supermercados es violeta y mayoristas ámbar en las cuatro páginas.
- [ ] Los filtros de fecha y formato cambian todos los gráficos de la página.
- [ ] El tablero se lee bien a 1200 px y dentro del iframe del portfolio.
