# Preguntas de negocio

Diez preguntas que una cadena de supermercados, un mayorista o una empresa de pagos se haría con estos datos. Cada una está en un archivo de [`sql/preguntas/`](../sql/preguntas). `python -m lupa.preguntas` las corre y deja cada resultado en `data/resultados/`, que es la fuente del tablero.

Todos los números salen de la descarga del 29/12/2026. El **año móvil** va de noviembre a octubre: los 48 meses forman cuatro años completos, del «nov 2022 – oct 2023» al «nov 2025 – oct 2026». Los montos a precios constantes están en millones de pesos de 2017.

## Resumen

| # | Pregunta | Respuesta corta |
|---|---|---|
| P01 | ¿Las ventas crecen de verdad o es la inflación? | Es inflación. De 36 meses comparables, las ventas reales crecieron contra el año anterior en 10 en supermercados y en 4 en mayoristas |
| P02 | ¿Cuánto vendió cada formato por año, sin inflación? | En cuatro años, los supermercados venden 12,1 % menos y los mayoristas 22,6 % menos |
| P03 | ¿Dónde están el piso y el techo? | El techo fue en octubre de 2023 y el piso es ahora: septiembre de 2026 en supermercados y octubre de 2026 en mayoristas |
| P04 | ¿Qué rubros ganan lugar en la canasta? | Carnes, en los dos formatos. Pierden bebidas y electrónicos |
| P05 | ¿Qué rubros de alimentos le ganan a la inflación de alimentos? | Sólo carnes, en el último año |
| P06 | ¿Cuánto pesa el canal online? | Un 3,1 % estable, que sube a 3,7 % en los meses de Hot Sale y CyberMonday |
| P07 | ¿Cómo cambia el mix de medios de pago? | Cae el efectivo y crecen el crédito y los «otros medios». En mayoristas, «otros» ya es el primer medio |
| P08 | ¿La gente pasa del supermercado al mayorista? | No: el mayorista pasó del 15,0 % al 13,5 % de las ventas de los dos formatos |
| P09 | ¿Qué meses venden más que el promedio? | Diciembre (+26 %). Septiembre y febrero son los más flojos |
| P10 | ¿La inflación del mes cambia el mix de pagos? | No mes a mes. Sólo comparten una tendencia de largo plazo |

## P01 · ¿Las ventas crecen de verdad o es la inflación?

**Para:** todas las postulaciones. **SQL:** subconsulta con `LAG(…, 12) OVER (PARTITION BY … ORDER BY …)` y JOIN con el IPC.

A precios corrientes, las ventas crecen todos los meses. A precios constantes, de los 36 meses que tienen contra qué compararse, crecieron en 10 en supermercados y en 4 en mayoristas. En octubre de 2026 el IPC interanual es de 33,1 %. Las ventas subieron 26,2 % en supermercados y 21,9 % en mayoristas, y a precios constantes caen 2,2 % y 5,0 %.

**Qué haría:** reportar siempre las dos series juntas. En Argentina, un tablero que sólo muestra pesos corrientes da buenas noticias falsas.

## P02 · ¿Cuánto vendió cada formato por año, sin inflación?

**Para:** GDN, Carrefour, Cencosud. **SQL:** CTE con `GROUP BY` por año móvil, `LAG` para la variación anual y `FIRST_VALUE` para la acumulada.

| Año móvil | Supermercados (constantes) | Variación | Mayoristas (constantes) | Variación |
|---|---|---|---|---|
| nov 2022 – oct 2023 | 305.457 | — | 54.071 | — |
| nov 2023 – oct 2024 | 272.380 | −10,8 % | 47.117 | −12,9 % |
| nov 2024 – oct 2025 | 275.406 | +1,1 % | 43.050 | −8,6 % |
| nov 2025 – oct 2026 | 268.620 | −2,5 % | 41.856 | −2,8 % |

En cuatro años, los supermercados acumulan −12,1 % y los mayoristas −22,6 %. Los supermercados tuvieron un año de leve recuperación. Los mayoristas cayeron los tres años.

**Qué haría:** proyectar el próximo año sobre la base actual y no sobre la de 2023, que ya no es comparable.

## P03 · ¿Dónde están el piso y el techo?

**Para:** Carrefour, GDN Data Insights. **SQL:** promedio móvil de 3 meses (`AVG … ROWS BETWEEN 2 PRECEDING AND CURRENT ROW`), `RANK` para el piso y el techo, y `MIN … OVER` para la distancia al piso.

En la serie desestacionalizada, el techo de los dos formatos es **octubre de 2023**. El piso no quedó atrás: es el presente. Septiembre de 2026 en supermercados (−20,1 % desde el techo) y octubre de 2026 en mayoristas (−34,4 %).

**Qué haría:** no planificar con una recuperación ya en marcha. El promedio móvil sigue bajando en los dos formatos.

## P04 · ¿Qué rubros ganan y pierden lugar en la canasta?

**Para:** GDN Product Owner y Analista Funcional (compras, abastecimiento y pricing), Carrefour. **SQL:** participación con `SUM(SUM(…)) OVER (PARTITION BY …)`, `FILTER` con subconsultas para el primer y el último año, y `RANK` de ganadores.

Comparando el primer año móvil con el último:

| | Ganan | Pierden |
|---|---|---|
| Supermercados | Carnes +3,1 pp (de 11,1 % a 14,2 %), lácteos +0,6 pp | Electrónicos −2,5 pp (de 6,7 % a 4,2 %), bebidas −2,2 pp |
| Mayoristas | Almacén +1,7 pp (de 42,4 % a 44,1 %), carnes +1,1 pp | Limpieza y perfumería −1,6 pp, bebidas −0,8 pp, electrónicos −0,8 pp |

**Cuidado:** la participación está a precios corrientes. Que la carne gane lugar puede ser porque se compra más o porque subió más que el resto, y estos datos no permiten separarlo.

**Qué haría:** revisar el surtido y el espacio de electrónicos y bebidas, que pierden en los dos formatos, antes de seguir invirtiendo en ellos.

## P05 · ¿Qué rubros de alimentos le ganan a la inflación de alimentos?

**Para:** GDN (pricing), Carrefour, Cencosud. **SQL:** dos CTE (rubros e IPC por año móvil), JOIN y `LAG` por rubro.

Es una **estimación**: el INDEC no publica los rubros a precios constantes, así que se deflacta cada rubro con el IPC de alimentos, que en el último año subió 33,9 % en promedio. Sólo **carnes** le gana, con +6,1 % real estimado en supermercados y +5,3 % en mayoristas. **Bebidas** es la que más pierde, con −14,0 % y −13,5 %.

**Cuidado:** cada rubro tiene su propia inflación. Si la carne subió más que el promedio de alimentos, parte de ese «le gana» es precio y no volumen.

**Qué haría:** cruzar este resultado con el IPC por rubro antes de decidir precios, y usarlo como alerta y no como medida exacta.

## P06 · ¿Cuánto pesa el canal online y sube con Hot Sale y CyberMonday?

**Para:** Southbay, OLIVER, Mercado Libre Marketing. **SQL:** `SUM … FILTER (WHERE canal = 'online')`, promedio por año móvil con ventana, `RANK` de meses y LEFT JOIN al calendario comercial.

El canal online pesa **entre 3,1 % y 3,2 %** de las ventas de los supermercados y no creció en cuatro años (3,22 % el primer año, 3,14 % el último). En los 8 meses con Hot Sale o CyberMonday sube a 3,69 % en promedio, contra 3,05 % del resto. **7 de los 8 meses con más participación online son meses de esos eventos**: los cuatro CyberMonday y los Hot Sale de 2023, 2024 y 2025.

**Qué haría:** concentrar la inversión online en esos dos eventos, que es cuando el cliente ya está dispuesto a comprar por ese canal. Fuera de ellos el canal no crece solo.

## P07 · ¿Cómo cambia el mix de medios de pago?

**Para:** Mercado Pago, Sr PM eCommerce y Pagos, Cashea. **SQL:** participación con ventana sobre agregados y `FIRST_VALUE` para el cambio desde el primer año.

| Medio | Supermercados (primer → último año) | Mayoristas (primer → último año) |
|---|---|---|
| Efectivo | 25,8 % → 16,8 % (−9,0 pp) | 35,4 % → 24,9 % (−10,5 pp) |
| Débito | 31,8 % → 24,9 % (−7,0 pp) | 22,7 % → 15,8 % (−6,8 pp) |
| Crédito | 36,9 % → 43,0 % (+6,2 pp) | 22,4 % → 26,4 % (+4,0 pp) |
| Otros medios | 5,6 % → 15,3 % (+9,8 pp) | 19,5 % → 32,9 % (+13,4 pp) |

En los mayoristas, «otros medios» ya es el primer medio de pago. El INDEC no detalla qué incluye. Es una **hipótesis** que buena parte sean billeteras virtuales, QR y transferencias, y habría que confirmarlo con datos propios.

**Qué haría:** para un adquirente o una billetera, el mayorista es el formato donde los medios que no son tarjeta crecen más rápido. Ahí iría el primer piloto comercial.

## P08 · ¿La gente pasa del supermercado al mayorista?

**Para:** GDN, Carrefour, Cencosud. **SQL:** `SUM … FILTER (WHERE formato = 'mayorista')` sobre el total de los dos formatos, por año móvil.

Participación del mayorista en las ventas a precios constantes de los dos formatos: 15,0 %, 14,8 %, 13,5 % y 13,5 %. **No hay pase al mayorista**: en estos cuatro años el mayorista perdió más que el supermercado.

**Qué haría:** no dar por hecho que en una crisis la gente se va al mayorista. Con estos datos pasó lo contrario.

## P09 · ¿Qué meses venden más que el promedio y qué eventos caen en ellos?

**Para:** OLIVER (calendario comercial), Cencosud (retail media). **SQL:** factor estacional (serie original sobre desestacionalizada) promediado por mes, y LEFT JOIN con `STRING_AGG` al calendario.

**Diciembre** vende 25,9 % más que un mes promedio en supermercados y 23,5 % en mayoristas, con el aguinaldo y las fiestas. **Septiembre** es el más flojo (−7,9 % y −8,8 %), seguido de **febrero**. Mayo, con Hot Sale, está por debajo del promedio en supermercados (−4,7 %): el evento mueve el canal online (P06), pero no el total.

**Qué haría:** para retail media, vender diciembre como el mes premium y armar en septiembre una acción que compense el bajón.

## P10 · ¿La inflación del mes cambia el mix de medios de pago?

**Para:** Mercado Pago, Cashea, eCommerce y Pagos. **SQL:** `CORR` y `REGR_SLOPE` en niveles y en diferencias (cambio contra el mes anterior, con `LAG`).

En niveles parece que sí. En supermercados, la participación del débito correlaciona 0,74 con la inflación mensual y la del crédito −0,53. Pero **en diferencias la relación desaparece** (entre −0,12 y 0,13 en todos los medios): un mes con más inflación no mueve el mix ese mes. Las dos series comparten una tendencia: la inflación bajó y, a la vez, el crédito y los otros medios crecieron.

**Qué haría:** no vender «con inflación alta la gente usa más débito» como hallazgo. Es el error clásico de correlacionar dos series con tendencia, y este análisis lo muestra.

## Técnicas de SQL que se usan

| Técnica | Dónde |
|---|---|
| JOIN entre hechos y dimensiones | Todas |
| LEFT JOIN | P06, P09 y los controles de calidad |
| Subconsultas | P01, P04 y P05 |
| CTE (`WITH`) | P02 a P10 |
| `GROUP BY` y agregaciones | Todas |
| `FILTER` en agregaciones | P04, P06 y P08 |
| `LAG`, `FIRST_VALUE`, `RANK` | P01 a P07 y P10 |
| Ventanas con marco (`ROWS BETWEEN`) | P03 |
| Ventana sobre un agregado (`SUM(SUM(…)) OVER`) | P04 y P07 |
| `STRING_AGG`, `CORR`, `REGR_SLOPE` | P06, P09 y P10 |
