



# Módulo 1. Contrato de datos, ingesta y generador de datos sintéticos (`config/` y `src/ingestion/`)

En este paso construimos la frontera de entrada del *pipeline* `railpulse-analytics`: definimos el contrato de datos (`config/schema_contracts.yaml`), implementamos un generador reproducible de lotes sintéticos con incidencias controladas en `data/bronze/` y creamos el lector de ingesta con validación de esquema y métricas iniciales.



## 1.1. Reparto de tareas: qué haces tú/el equipo vs. qué delegas en el agente

| Tarea del Módulo 1                                                                                                                                                    | Quién la ejecuta                                                  | Por qué se asigna así                                                                                                                                                                    |
| --------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Crear rama de trabajo (`feat/ingestion`) y mantener el árbol limpio**                                                                                               | Desarrollador / equipo                                            | Aísla los cambios del módulo y facilita la revisión por *Pull Request*.                                                                                                                  |
| **Definir las reglas de negocio del contrato y los casos de error**                                                                                                   | Desarrollador / equipo                                            | Asegura que el generador reproduzca exactamente los problemas reales del enunciado (`event_id` duplicado, `train_id` nulo, fechas mixtas/sin huso, `passengers_est < 0`, cancelaciones). |
| **Proponer plan técnico y redactar código base (`config/schema_contracts.yaml`, `src/ingestion/generator.py`, `src/ingestion/reader.py`, `tests/test_ingestion.py`)** | Agente de Copilot (planificación → implementación)                | Genera código modular, tipado y pruebas iniciales respetando `AGENTS.md` y las instrucciones por ruta.                                                                                   |
| **Ejecutar pruebas, inspeccionar el *diff* y validar casos límite**                                                                                                   | Agente (ejecución/diagnóstico) + Desarrollador (revisión crítica) | Se comprueba que el código funciona y que no inventa dependencias ni rutas rotas.                                                                                                        |



## 1.2. Cómo hacerlo en VS Code + GitHub Copilot

### 1. Prepara la rama en Git y verifica el contexto activo

1. Crea y cambia a una rama desde `main` (por ejemplo, `git checkout -b feat/ingestion`).
2. Comprueba que `AGENTS.md` y `.github/instructions/pipelines.instructions.md` están presentes: Copilot los aplicará automáticamente al trabajar sobre `src/ingestion/`.
3. Si tienes configurada una **Skill** (por ejemplo, de generación de datos sintéticos o auditoría de esquema) o revisas tus **Tools** activas en *Customizations*, tenlas a mano para invocarlas cuando encajen.


### 2. Delega la planificación del contrato y del módulo de ingesta

Abre el chat de Copilot en VS Code en modo agente / planificación y pide primero el plan **sin modificar ficheros**:

```text
Actúa en modo planificación: no edites ni crees archivos todavía.
Propón un plan para implementar el Módulo 1 de `railpulse-analytics` siguiendo `AGENTS.md` y las instrucciones del proyecto:
1. `config/schema_contracts.yaml`: contrato de la capa Bronze con las columnas `event_id`, `train_id`, `line_code`, `station_code`, `scheduled_ts`, `actual_ts`, `status`, `passengers_est`, sus tipos esperados, nulabilidad y reglas básicas.
2. `src/ingestion/generator.py`: generador reproducible (con semilla/seed configurable) que escriba lotes de prueba (CSV o JSONL) en `data/bronze/` con registros válidos y errores intencionados (duplicados por `event_id`, nulos o espacios en `train_id`/`station_code`, mayúsculas/minúsculas en `line_code`, fechas en formatos mixtos/con o sin zona horaria, `status` `CANCELLED` con `actual_ts` nulo y `passengers_est` negativo o nulo).
3. `src/ingestion/reader.py`: lector que cargue ficheros de `data/bronze/`, valide que existan las columnas requeridas del contrato y devuelva los datos junto con métricas de ingesta (ficheros leídos, filas cargadas, columnas faltantes si aplica).
4. `tests/test_ingestion.py`: pruebas unitarias con `pytest` usando directorios temporales (`tmp_path`) para reproducibilidad, errores de contrato y casos límite.
```

Salida con la planificación del módulo 1

![Salida con la planificación del módulo 1](imgs/04_planificacion_modulo_1.png)


### 3. Ejecuta la implementación por incrementos pequeños

Una vez revisado el plan, pídele al agente que implemente primero el contrato y el generador, y después el lector y los tests (o en dos pasos cortos para revisar el *diff* con calma):

```text
Ejecuta el plan para `config/schema_contracts.yaml` y `src/ingestion/generator.py`.
Mantén las funciones pequeñas, tipadas y sin rutas absolutas ni dependencias innecesarias.
```

Después, en un segundo mensaje:

```text
Ahora implementa `src/ingestion/reader.py` y `tests/test_ingestion.py` cubriendo lectura válida,
detección de columnas obligatorias ausentes y reproducibilidad del generador con `tmp_path`.
```

### 4. Lanza verificaciones y audita los cambios en VS Code

1. Ejecuta las pruebas desde la terminal integrada (o permite al agente ejecutar `pytest` y revisar la salida).
2. Abre la pestaña **Source Control** en VS Code y revisa el *diff* de cada archivo:
    - ¿El generador crea realmente los casos de error necesarios para probar el Módulo 2 (`Silver`)?
    - ¿El lector falla de forma explícita y clara cuando falta una columna obligatoria del contrato?
    - ¿Se han evitado ficheros grandes o datos de salida versionados dentro de `data/bronze/`?


3. Haz un *commit* claro en la rama `feat/ingestion` (por ejemplo, `feat(ingestion): add Bronze schema contract, synthetic generator and reader`).



## 1.3. Cierre del Módulo 1

Cuando completes este paso tendrás listo:

- El contrato de entrada en `config/schema_contracts.yaml`.
- El generador sintético reproducible y el lector con validación de esquema en `src/ingestion/`.
- Pruebas unitarias iniciales en `tests/test_ingestion.py` ejecutándose con `pytest`.
