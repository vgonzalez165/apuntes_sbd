
# Enunciado del proyecto: *Pipeline* de movilidad y puntualidad ferroviaria (`railpulse-analytics`)

## 1. Contexto y objetivo del problema

La operadora ferroviaria **RailPulse** recibe diariamente registros de paso y llegada de trenes de media distancia y cercanías procedentes de distintos sistemas de señalización de estaciones. Debido a reintentos de red, relojes desajustados y fallos puntuales en sensores, los ficheros brutos (*capa Bronze*) llegan con duplicados, formatos de fecha heterogéneos, retrasos negativos erróneos y valores nulos en campos críticos.

El objetivo del equipo es desarrollar un **pipeline modular de ingeniería de datos en Python/PySpark (o Pandas/Parquet)** utilizando **VS Code + GitHub Copilot con flujo de trabajo agéntico** que transforme esos datos brutos en una capa limpia (*Silver*) y genere indicadores agregados de puntualidad (*Gold*), garantizando trazabilidad, calidad del dato y pruebas automatizadas.

---

## 2. Esquema de datos de entrada (Capa Bronze)

Los ficheros de entrada se almacenan en formato CSV o JSON Lines dentro de `data/bronze/` con las siguientes columnas esperadas:

| Campo            | Tipo esperado | Descripción                                       | Problemas habituales en origen               |
| ---------------- | ------------- | ------------------------------------------------- | -------------------------------------------- |
| `event_id`       | `string`      | Identificador único del evento de registro        | Duplicados exactos por reintentos de envío   |
| `train_id`       | `string`      | Código del tren (ej. `MD-4021`, `C1-108`)         | Valores nulos o espacios en blanco           |
| `line_code`      | `string`      | Línea ferroviaria (ej. `C1`, `C2`, `MD-NORTE`)    | Mezcla de mayúsculas/minúsculas (`c1`, `C1`) |
| `station_code`   | `string`      | Código de estación (ej. `LEO`, `MAD-CH`, `VAL-N`) | Códigos vacíos o no normalizados             |
| `scheduled_ts`   | `timestamp`   | Hora programada de llegada/paso (ISO-8601)        | Formatos mixtos o sin zona horaria explícita |
| `actual_ts`      | `timestamp`   | Hora real registrada (ISO-8601)                   | Nulos en trenes cancelados o sensores caídos |
| `status`         | `string`      | Estado (`ON_TIME`, `DELAYED`, `CANCELLED`)        | Inconsistente respecto al retraso calculado  |
| `passengers_est` | `int`         | Estimación de viajeros a bordo                    | Valores negativos (`-1`) o nulos             |

---

## 3. Requisitos funcionales por módulos / fases del proyecto

El proyecto se divide en **cuatro módulos principales** con contratos de entrada y salida bien definidos para que el equipo pueda trabajar en paralelo en ramas de Git, con un integrante responsable de coordinar cada apartado:

### Módulo 1: Ingesta y generador de datos sintéticos (`src/ingestion/`)

* Crear un generador reproducible de lotes sintéticos en `data/bronze/` que simule tanto registros válidos como errores controlados (duplicados, nulos en `train_id`, fechas en formato local/UTC, pasajeros negativos y trenes cancelados).
* Implementar el lector de ingesta que cargue los ficheros brutos, valide la presencia de las columnas mínimas del contrato y registre métricas de lectura.

### Módulo 2: Limpieza, normalización y calidad del dato (`src/transform/silver.py`)

* Eliminar registros duplicados por `event_id`.
* Descartar a una ruta o informe de cuarentena (`data/quarantine/`) los registros sin `train_id` o sin `station_code`, o con `scheduled_ts` inválido, registrando el motivo del descarte.
* Normalizar `line_code` y `station_code` (mayúsculas y sin espacios laterales) y convertir `scheduled_ts` y `actual_ts` a **UTC**.
* Calcular `delay_minutes` (`(actual_ts - scheduled_ts)` en minutos) para trenes no cancelados, corrigiendo o marcando anomalías extremas (por ejemplo, adelantos irreales superiores a 15 minutos o retrasos superiores a 600 minutos) y normalizando `passengers_est < 0` a `null`.
* Persistir el resultado limpio en `data/silver/` particionado por fecha (`event_date`).

### Módulo 3: Agregaciones analíticas de puntualidad (`src/transform/gold.py`)

* Leer la capa `Silver` y calcular métricas diarias por línea (`line_code`) y estación (`station_code`):
* Total de circulaciones válidas y total de cancelaciones.
* Porcentaje de puntualidad (considerando puntual todo tren con `delay_minutes <= 5`).
* Retraso medio y percentil 95 (`p95`) de retraso en minutos.
* Total de viajeros estimados.


* Guardar las tablas analíticas en `data/gold/` (Parquet) junto con un resumen ejecutivo en JSON (`data/gold/summary.json`).

### Módulo 4: Orquestación, calidad y pruebas automatizadas (`src/pipeline.py` y `tests/`)

* Integrar la ejecución completa de punta a punta mediante un comando único configurable por CLI o variables de entorno.
* Emitir un informe de auditoría de calidad por ejecución (`data/reports/quality_report.json`) con conteos de registros leídos, aceptados en Silver, enviados a cuarentena (desglosados por motivo) y agregados en Gold.
* Implementar una batería completa de pruebas con `pytest` que verifique cada transformación y caso límite sin depender de rutas absolutas ni datos externos.



## 4. Requisitos transversales de ingeniería y trabajo con Copilot

1. **Configuración agéntica compartida en el repositorio:**
    - Fichero `AGENTS.md` en la raíz con arquitectura, convenciones, reglas de trabajo y comandos de verificación.
    - Ficheros específicos en `.github/instructions/` (al menos para transformaciones/datos y para tests).
    - Al menos una **Skill** reutilizable del proyecto (por ejemplo, generación de lotes de prueba o auditoría de esquema/calidad) y un perfil de **Agent** especializado (por ejemplo, revisor de código y contratos de datos).
2. **Colaboración en equipo:**
    - Trabajo en ramas por módulo (`feat/ingestion`, `feat/silver`, `feat/gold`, `feat/orchestration-tests`) y fusión a `main` mediante *Pull Requests* revisadas por al menos otro compañero.
    - Cero secretos ni rutas locales absolutas en ficheros versionados.
3. **Verificación obligatoria:**
   - Todos los tests (`pytest`) y comprobaciones de estilo/linters deben pasar antes de integrar cualquier PR.


