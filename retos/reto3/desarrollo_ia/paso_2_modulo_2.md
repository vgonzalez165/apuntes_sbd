


# Módulo 2. Limpieza, normalización y calidad del dato (`src/transform/silver.py`)

En este módulo transformamos los datos brutos (*Bronze*) en una capa limpia, tipada y trazable (*Silver*), separando los registros inválidos hacia una ruta de cuarentena con motivo explícito y registrando métricas de calidad.

---

## 2.1. Reparto de tareas: qué haces tú/el equipo vs. qué delegas en el agente

| Tarea del Módulo 2                                                                           | Quién la ejecuta                                                    | Por qué se asigna así                                                                                                                                             |
| -------------------------------------------------------------------------------------------- | ------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Crear rama (`feat/silver`) y acordar criterios de cuarentena/anomalías**                   | Desarrollador / equipo (con el responsable de la fase)              | Evita ambigüedades: por ejemplo, decidir si un adelanto de 30 minutos o un `passengers_est < 0` se corrige, se marca o se manda a cuarentena.                     |
| **Planificar y redactar `src/transform/silver.py` y `tests/test_silver.py`**                 | Agente de Copilot (planificación → implementación)                  | Aplica automáticamente `AGENTS.md` y `pipelines.instructions.md` (`src/**/*.py`) para escribir transformaciones puras, normalización a UTC y pruebas unitarias.   |
| **Inspeccionar el *diff*, revisar casos límite de fechas/zonas horarias y validar `pytest`** | Agente (ejecución y diagnóstico) + Desarrollador (revisión crítica) | Las fechas sin huso horario, trenes `CANCELLED` con `actual_ts` nulo y particionado por fecha son fuentes clásicas de bugs sutiles que conviene verificar a mano. |

---

## 2.2. Cómo hacerlo en VS Code + GitHub Copilot (paso a paso)

### 1. Prepara la rama en Git y revisa el contexto

1. Crea tu rama desde la base actualizada (por ejemplo, `git checkout -b feat/silver`).
2. Comprueba que `.github/instructions/pipelines.instructions.md` (`applyTo: "src/**/*.py"`) está alineada con las reglas del Módulo 2 (deduplicación por `event_id`, cuarentena con `reason`, normalización a UTC, `line_code` y `station_code` en mayúsculas sin espacios laterales, cálculo de `delay_minutes` y particionado por `event_date`).

### 2. Delega primero la planificación (sin modificar ficheros todavía)

Abre el chat de Copilot en VS Code en modo agente / planificación y pide el plan:

```text
Actúa en modo planificación: no edites ni crees archivos todavía.
Propón un plan para implementar `src/transform/silver.py` y `tests/test_silver.py` en `railpulse-analytics` siguiendo `AGENTS.md` y `.github/instructions/pipelines.instructions.md`:
1. Deduplicación por `event_id` (registrando cuántos duplicados se eliminan).
2. Cuarentena (`data/quarantine/`) de registros sin `train_id`, sin `station_code` o con `scheduled_ts` inválido/no parseable, guardando el motivo (`quarantine_reason`) y métricas por motivo.
3. Normalización de `line_code` y `station_code` (`.strip().upper()`) y conversión de `scheduled_ts` y `actual_ts` a UTC (manejando timestamps con o sin zona horaria explícita y `actual_ts` nulo en trenes `CANCELLED`).
4. Cálculo de `delay_minutes` (`(actual_ts - scheduled_ts)` en minutos para registros no cancelados con `actual_ts` presente), tratamiento de anomalías extremas (adelantos > 15 min o retrasos > 600 min, registrando incidencias/marcas) y normalización de `passengers_est < 0` a `None`/nulo.
5. Escritura de la capa Silver particionada por `event_date` (derivado de `scheduled_ts` en UTC) y devolución/registro de métricas de calidad.
6. Pruebas en `tests/test_silver.py` cubriendo duplicados, cuarentena por cada motivo, conversión a UTC, cancelaciones, anomalías de retraso, pasajeros negativos y particionado por fecha.

```

### 3. Ejecuta la implementación por incrementos pequeños

Revisa el plan y pídele al agente que construya primero `src/transform/silver.py`:

```text
Ejecuta el plan para `src/transform/silver.py`.
Divide la lógica en funciones claras y fáciles de probar (por ejemplo: deduplicación, validación/cuarentena, normalización temporal/códigos, cálculo de retrasos y persistencia). Evita rutas absolutas o secretos.

```

A continuación, pide los tests en un paso separado para revisar bien la cobertura:

```text
Implementa `tests/test_silver.py` usando `tmp_path` y datos sintéticos controlados que cubran todos los casos del plan, incluyendo `CANCELLED` con `actual_ts` nulo y `passengers_est` negativo.

```

### 4. Verifica, audita el *diff* y haz *commit*

1. Ejecuta `pytest` (o permite que el agente lo lance y comparta el resultado) y comprueba que todos los tests pasan.
2. Revisa el *diff* en VS Code poniendo especial atención a:
    - **Fechas y zonas horarias:** qué ocurre si llega una fecha *naive* (sin offset/Z) vs. una con zona horaria distinta a UTC, o un `actual_ts` anterior a `scheduled_ts` en un tren cancelado.
    - **Cuarentena y métricas:** que ningún registro inválido entre por descuido en la salida Silver y que los conteos sean coherentes.
    - **Alcance:** que el agente no haya tocado archivos fuera de `src/transform/silver.py` y `tests/test_silver.py`.

3. Haz *commit* en `feat/silver` (por ejemplo, `feat(silver): implement cleaning, quarantine, UTC normalization and tests`).



## 2.3. Cierre del Módulo 2

Al terminar este paso tendrás:

- La lógica de limpieza, cuarentena, normalización y particionado en `src/transform/silver.py`.
- Una batería de pruebas en `tests/test_silver.py` validando reglas de calidad y casos límite.
