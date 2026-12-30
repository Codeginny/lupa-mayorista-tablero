# Modelo de datos

`python -m lupa.modelo` arma `data/lupa.duckdb` en cuatro pasos:

1. **Staging** ([`01_staging.sql`](../sql/01_staging.sql)): carga los CSV limpios tal cual en `stg_ventas` y `stg_ipc`, y el calendario comercial en `stg_calendario`.
2. **Dimensiones** ([`02_dimensiones.sql`](../sql/02_dimensiones.sql)): salen de la configuración, no de los datos. Así, si falta un mes en los hechos, se nota.
3. **Controles de calidad** ([`sql/calidad/`](../sql/calidad)): 12 consultas sobre el staging. Si un control bloqueante encuentra errores, el modelo no se arma y el comando falla con el detalle.
4. **Hechos** ([`03_hechos.sql`](../sql/03_hechos.sql)): el total por mes y cada apertura en formato largo, con `UNPIVOT`, más el calendario comercial.

## Esquema

Es una **constelación**: cinco tablas de hechos que comparten las dimensiones de fecha y formato. Cada apertura (rubro, medio de pago, canal) suma además su propia dimensión.

```mermaid
erDiagram
    dim_fecha ||--o{ hecho_ventas : fecha_id
    dim_fecha ||--o{ hecho_ventas_rubro : fecha_id
    dim_fecha ||--o{ hecho_ventas_medio_pago : fecha_id
    dim_fecha ||--o{ hecho_ventas_canal : fecha_id
    dim_fecha ||--o{ hecho_ipc : fecha_id
    dim_formato ||--o{ hecho_ventas : formato_id
    dim_formato ||--o{ hecho_ventas_rubro : formato_id
    dim_formato ||--o{ hecho_ventas_medio_pago : formato_id
    dim_formato ||--o{ hecho_ventas_canal : formato_id
    dim_fecha ||--o{ calendario_comercial : fecha_id
    dim_rubro ||--o{ hecho_ventas_rubro : rubro_id
    dim_medio_pago ||--o{ hecho_ventas_medio_pago : medio_pago_id
    dim_canal ||--o{ hecho_ventas_canal : canal_id

    hecho_ventas {
        int fecha_id
        int formato_id
        double ventas_corrientes
        double ventas_constantes
        double indice_original
        double indice_desestacionalizado
        double indice_tendencia_ciclo
    }
    hecho_ventas_rubro {
        int fecha_id
        int formato_id
        int rubro_id
        double ventas_corrientes
    }
    hecho_ventas_medio_pago {
        int fecha_id
        int formato_id
        int medio_pago_id
        double ventas_corrientes
    }
    hecho_ventas_canal {
        int fecha_id
        int formato_id
        int canal_id
        double ventas_corrientes
    }
    hecho_ipc {
        int fecha_id
        double ipc_general
        double ipc_alimentos
        double ipc_general_var_mensual
        double ipc_general_var_interanual
        double ipc_alimentos_var_mensual
        double ipc_alimentos_var_interanual
    }
```

| Tabla | Filas | Grano | Contenido |
|---|---|---|---|
| `dim_fecha` | 48 | Mes | `fecha_id` (AAAAMM), año, mes, nombre del mes, etiqueta («nov 2022»), trimestre, semestre y año móvil de noviembre a octubre (`anio_movil`, `anio_movil_etiqueta`): los 48 meses forman 4 años completos |
| `dim_formato` | 2 | Formato | Supermercados y autoservicios mayoristas |
| `dim_rubro` | 11 | Rubro | Nombre y grupo: «Alimentos y bebidas» (los 7 que forman el subtotal del INDEC) u «Otros rubros» |
| `dim_medio_pago` | 4 | Medio de pago | Efectivo, débito, crédito y otros, con su tipo (efectivo, tarjeta u otros) |
| `dim_canal` | 2 | Canal | Salón de ventas y canales online |
| `hecho_ventas` | 96 | Mes × formato | Ventas a precios corrientes y constantes, y los tres índices |
| `hecho_ventas_rubro` | 1.008 | Mes × formato × rubro | 48 × 11 de supermercados y 48 × 10 de mayoristas, que no tienen rotisería |
| `hecho_ventas_medio_pago` | 384 | Mes × formato × medio | 96 × 4 |
| `hecho_ventas_canal` | 96 | Mes × formato × canal | Sólo supermercados: 48 × 2 |
| `hecho_ipc` | 48 | Mes | IPC general y de alimentos, con sus variaciones |
| `calendario_comercial` | 32 | Mes × evento | Aguinaldo, fiestas, Día del Padre, del Niño y de la Madre, Hot Sale y CyberMonday, con fuente y marca de verificado |

Los montos de los hechos están en millones de pesos. Las aperturas por rubro, medio de pago y canal están a precios corrientes, así que se analizan como participación sobre el total del mes. El [diccionario de datos](diccionario.md) tiene el detalle.

Además quedan `control_calidad`, con una fila por control y la cantidad de errores, y `errores_calidad`, con cada error encontrado, su mes, su formato y el detalle.

## Controles de calidad

Cada control es un archivo SQL. La primera línea indica el código, la severidad y la descripción, y la consulta devuelve las filas con problemas.

| Código | Control | Severidad |
|---|---|---|
| DQ01 | Mes faltante, repetido o fuera del período en ventas | Bloqueante |
| DQ02 | Formato que no está en `dim_formato` | Bloqueante |
| DQ03 | Total del mes vacío (ventas o índices) | Bloqueante |
| DQ04 | Apertura vacía donde el INDEC sí publica | Bloqueante |
| DQ05 | Monto o índice negativo o en cero | Bloqueante |
| DQ06 | Los medios de pago no suman las ventas a precios corrientes | Bloqueante |
| DQ07 | Los rubros no suman las ventas a precios corrientes | Bloqueante |
| DQ08 | Salón y online no suman las ventas a precios corrientes | Bloqueante |
| DQ09 | Salto de más de 15 % contra el mes anterior en la serie desestacionalizada | Advertencia |
| DQ10 | Mes faltante, repetido o vacío en el IPC | Bloqueante |
| DQ11 | Variación mensual negativa del IPC | Advertencia |
| DQ12 | Evento del calendario comercial fuera del período o sin datos | Bloqueante |

- **Tolerancia de las sumas (DQ06 a DQ08):** 0,01 millones, es decir, 10.000 pesos por mes. Alcanza para el redondeo a tres decimales y detecta cualquier error de carga real.
- **Vacíos esperados (DQ04):** los mayoristas no tienen apertura por canal desde agosto de 2022 ni rubro de rotisería. No cuentan como error.
- **Advertencias (DQ09 y DQ11):** no frenan el modelo. Marcan algo raro que hay que explicar antes de usarlo en un hallazgo.

Con la descarga del 29/12/2026, los 12 controles dan **0 errores**. Los tests siembran un error por control y verifican que salte el control que corresponde y ningún otro.
