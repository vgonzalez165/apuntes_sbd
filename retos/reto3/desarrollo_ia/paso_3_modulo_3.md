


# Módulo 3. Agregaciones analíticas de puntualidad (`src/transform/gold.py`)

En este módulo partimos de la capa limpia (*Silver*) para construir la capa analítica (*Gold*) orientada a explotación: métricas diarias por línea (`line_code`) y estación (`station_code`) almacenadas en Parquet, junto con un resumen ejecutivo en `data/gold/summary.json`.

---

## 3.1. Reparto de tareas: qué haces tú/el equipo vs. qué delegas en el agente

| Tarea del Módulo 3 | Quién la ejecuta | Por qué se asigna así |
| --- | --- | --- |
| **Crear rama (`feat/gold`) y validar definiciones de negocio/estadística** | Desarrollador / equipo (con el responsable de la fase) | Evita ambigüedades en fórmulas: cómo se define el porcentaje de puntualidad (`delay_minutes <= 5`), qué ocurre con trenes `CANCELLED` en el cálculo de retraso o cómo se calcula el percentil `p95`. |
| **Planificar y redactar `src/transform/gold.py` y `tests/test_gold.py**` | Agente de Copilot (planificación → implementación) | Genera funciones modulares de agregación, serialización a Parquet/JSON y pruebas unitarias respetando `AGENTS.md` e instrucciones por ruta. |
| **Revisar el *diff*, comprobar casos sin datos/cancelaciones y validar `pytest**` | Agente (ejecución y diagnóstico) + Desarrollador (revisión crítica) | Los cálculos de percentiles, divisiones entre cero cuando no hay circulaciones o fechas sin retrasos válidos requieren revisión humana. |

---

## 3.2. Cómo hacerlo en VS Code + GitHub Copilot (paso a paso)

### 1. Prepara la rama en Git y verifica el contexto

1. Crea tu rama desde la base actualizada (por ejemplo, `git checkout -b feat/gold`).
2. Comprueba que `AGENTS.md` y `.github/instructions/pipelines.instructions.md` (`applyTo: "src/**/*.py"`) están activos para guiar el diseño de las funciones y la escritura de salidas.

### 2. Delega primero la planificación (sin modificar ficheros todavía)

Abre el chat de Copilot en VS Code en modo agente / planificación y solicita el plan:

```text
Actúa en modo planificación: no edites ni crees archivos todavía.
Propón un plan para implementar `src/transform/gold.py` y `tests/test_gold.py` en `railpulse-analytics` siguiendo `AGENTS.md` y `.github/instructions/pipelines.instructions.md`:
1. Lectura de la capa Silver (`data/silver/`): cargar registros limpios y normalizados (incluyendo `event_date`, `line_code`, `station_code`, `status`, `delay_minutes` y `passengers_est`).
2. Agregación diaria por `event_date`, `line_code` y `station_code`:
   - Total de circulaciones válidas (no canceladas) y total de cancelaciones (`status == "CANCELLED"`).
   - Porcentaje de puntualidad: proporción/porcentaje de circulaciones no canceladas con `delay_minutes <= 5` (manejando de forma segura el caso en que haya 0 circulaciones no canceladas).
   - Retraso medio (`mean_delay_minutes`) y percentil 95 (`p95_delay_minutes`) sobre retrasos válidos (manejando listas vacías o nulos sin fallar).
   - Total de viajeros estimados (`total_passengers_est`, sumando valores no nulos).
3. Persistencia: guardar la tabla agregada en formato Parquet dentro de `data/gold/` y generar `data/gold/summary.json` con un resumen global (por ejemplo, fechas cubiertas, total de filas agregadas, puntualidad global y línea/estación con mayor retraso o cancelaciones).
4. Pruebas en `tests/test_gold.py` usando `tmp_path` con datos sintéticos que verifiquen cálculos exactos de puntualidad (`<= 5` min), media, `p95`, cancelaciones, pasajeros nulos y particiones/tablas vacías.

```

### 3. Ejecuta la implementación por incrementos pequeños

Revisa el plan y pídele al agente que construya primero `src/transform/gold.py`:

```text
Ejecuta el plan para `src/transform/gold.py`.
Separa claramente las funciones de cálculo de métricas, generación del resumen y escritura a disco (Parquet y `summary.json`). Evita rutas absolutas o secretos.

```

Después, pide la batería de pruebas en un paso separado:

```text
Implementa `tests/test_gold.py` con `pytest` y `tmp_path` cubriendo el umbral de puntualidad de 5 minutos, trenes cancelados, cálculo de p95, valores nulos en `passengers_est` y generación de `summary.json`.

```

### 4. Verifica, audita el *diff* y haz *commit*

1. Ejecuta `pytest` (o permite que el agente lo lance y muestre los resultados) para verificar que todas las pruebas pasan.
2. Revisa el *diff* en VS Code comprobando:
* **Coherencia con el enunciado:** que la puntualidad usa `delay_minutes <= 5` y que tanto la tabla Parquet como `data/gold/summary.json` se generan en `data/gold/`.
* **Casos borde:** qué ocurre si en un día/línea/estación todos los trenes están cancelados o si `passengers_est` es `None` en todos los registros.
* **Alcance limpio:** que no se han modificado archivos ajenos al Módulo 3 ni introducido rutas locales absolutas.


3. Haz *commit* en `feat/gold` (por ejemplo, `feat(gold): add daily punctuality aggregations, summary JSON and tests`).

---

## 3.3. Cierre del Módulo 3

Al completar este módulo tendrás:

* Las agregaciones diarias por línea y estación y el resumen en `data/gold/summary.json` implementados en `src/transform/gold.py`.
* Las pruebas de validación analítica en `tests/test_gold.py` ejecutándose en verde.
