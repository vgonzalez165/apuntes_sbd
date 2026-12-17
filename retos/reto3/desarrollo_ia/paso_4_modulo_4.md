# Módulo 4. Orquestación, auditoría de calidad y pruebas end-to-end (`src/pipeline.py` y `tests/`)

En este último módulo unificamos todo el *pipeline* `railpulse-analytics` bajo un punto de entrada ejecutable por CLI y variables de entorno, generamos el informe de auditoría de calidad en `data/reports/quality_report.json` y cerramos las pruebas de integración y el flujo de trabajo en equipo.

---

## 4.1. Reparto de tareas: qué haces tú/el equipo vs. qué delegas en el agente

| Tarea del Módulo 4 | Quién la ejecuta | Por qué se asigna así |
| --- | --- | --- |
| **Crear rama (`feat/orchestration-tests`) y definir parámetros CLI / `.env.example**` | Desarrollador / equipo (con el responsable de la fase) | Garantiza que los nombres de argumentos, rutas por defecto y variables de entorno encajen con `.env.example` y con el uso del equipo. |
| **Planificar y redactar `src/pipeline.py`, `data/reports/quality_report.json` y `tests/test_pipeline_e2e.py**` | Agente de Copilot (planificación → implementación) | Coordina las llamadas a ingesta, Silver y Gold, consolida métricas y genera pruebas end-to-end aisladas con `tmp_path` siguiendo `AGENTS.md` e instrucciones por ruta. |
| **Ejecutar el flujo completo, revisar `quality_report.json` y auditar la PR** | Agente (ejecución y diagnóstico) + Desarrollador (revisión crítica y *code review* en equipo) | Verifica que los conteos entre Bronze, cuarentena, Silver y Gold cuadran y que no quedan restos ni errores ocultos antes de integrar en `main`. |

---

## 4.2. Cómo hacerlo en VS Code + GitHub Copilot (paso a paso)

### 1. Prepara la rama en Git y verifica el contexto

1. Crea tu rama desde la base actualizada (por ejemplo, `git checkout -b feat/orchestration-tests`).
2. Comprueba que `.github/instructions/pipelines.instructions.md` (`src/**/*.py`) y `.github/instructions/tests.instructions.md` (`tests/**/*.py`) están activos y que `.env.example` refleja las variables configurables.

### 2. Delega primero la planificación (sin modificar ficheros todavía)

Abre el chat de Copilot en VS Code en modo agente / planificación y pide el plan:

```text
Actúa en modo planificación: no edites ni crees archivos todavía.
Propón un plan para implementar `src/pipeline.py` y `tests/test_pipeline_e2e.py` en `railpulse-analytics` siguiendo `AGENTS.md` y las instrucciones del proyecto:
1. Orquestación CLI + variables de entorno: ejecutar el flujo completo (ingesta -> Silver -> Gold) aceptando argumentos CLI y/o variables de entorno (por ejemplo, rutas de entrada/salida, generación de datos sintéticos opcional o semilla, y ruta del informe).
2. Informe de calidad (`data/reports/quality_report.json`): consolidar métricas de toda la ejecución:
   - Registros leídos en Bronze y duplicados eliminados.
   - Registros enviados a cuarentena (total y desglose por motivo).
   - Registros aceptados en Silver y particiones generadas.
   - Filas agregadas en Gold y resumen ejecutivo.
   - Marca temporal de ejecución y estado final del proceso.
3. Pruebas end-to-end en `tests/test_pipeline_e2e.py`: usar `tmp_path` para ejecutar el pipeline completo de principio a fin y verificar que se generan Silver, cuarentena, Gold (`parquet` + `summary.json`) y `quality_report.json` con conteos coherentes.

```

### 3. Ejecuta la implementación por incrementos pequeños

Revisa el plan y pídele al agente que construya primero `src/pipeline.py`:

```text
Ejecuta el plan para `src/pipeline.py`.
Mantén una función `main()` limpia para CLI/entorno y funciones auxiliares claras para orquestar las etapas y escribir `quality_report.json`. Sin rutas absolutas ni secretos.

```

Después, pide la prueba end-to-end en un paso separado:

```text
Implementa `tests/test_pipeline_e2e.py` usando `pytest` y `tmp_path` para probar la ejecución completa del pipeline y validar la coherencia de los conteos en `quality_report.json` y los ficheros generados.

```

### 4. Verifica, revisa `quality_report.json` y cierra la PR en equipo

1. Ejecuta toda la batería de pruebas (`pytest`) y una ejecución de prueba del pipeline en un directorio o entorno limpio para inspeccionar `data/reports/quality_report.json`.
2. Revisa el *diff* en VS Code comprobando:
* **Cuadratura de métricas:** que la suma de registros en cuarentena y registros aceptados en Silver encaja con los registros únicos leídos en Bronze.
* **Portabilidad:** que las rutas por defecto son relativas al proyecto o configurables por entorno/CLI, sin rutas locales fijas.
* **Documentación actualizada:** que `AGENTS.md` o el `README.md` reflejan el comando final de ejecución si hubo ajustes respecto al plan inicial.


3. Haz *commit* en `feat/orchestration-tests` (por ejemplo, `feat(pipeline): add CLI/env orchestration, quality report and e2e tests`), abre la *Pull Request* hacia `main` y haz la revisión cruzada con el equipo.

---

## 4.3. Cierre del proyecto paso a paso

Con el **Módulo 4** completado, el proyecto `railpulse-analytics` cubre todo el ciclo:

1. Reglas compartidas y por ruta (`AGENTS.md`, `.github/copilot-instructions.md`, `.github/instructions/*.instructions.md`).
2. Contrato de datos, generador sintético y lector (`config/schema_contracts.yaml`, `src/ingestion/`).
3. Limpieza, cuarentena, normalización a UTC y cálculo de retrasos (`src/transform/silver.py`).
4. Agregaciones diarias de puntualidad y resumen (`src/transform/gold.py`).
5. Orquestación, informe de calidad y pruebas end-to-end (`src/pipeline.py`, `tests/`).

