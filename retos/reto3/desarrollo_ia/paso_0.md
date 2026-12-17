




# Paso 1. Arranque del repositorio y configuración de instrucciones base (`AGENTS.md` e `.github/instructions/`)

En este paso preparamos la base del repositorio `railpulse-analytics` y fijamos las reglas compartidas para el equipo y para GitHub Copilot antes de escribir el código del *pipeline*. La clave aquí es distinguir con claridad **qué hace el desarrollador/equipo** y **qué se delega en el agente**, además de **cómo operar en VS Code + GitHub Copilot** de forma controlada.



## 1.1. Reparto de tareas: qué haces tú/el equipo vs. qué delegas en el agente

En un enfoque agéntico disciplinado, delegar no significa soltar el control, sino asignar a la IA las tareas de redacción estructurada, síntesis y propuesta inicial bajo restricciones claras:

| Tarea del Paso 1                                                                                          | Quién la ejecuta                                                   | Por qué se asigna así                                                                                        |
| --------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------ |
| **Crear el repositorio, ramas y estructura de carpetas base**                                             | Desarrollador / equipo (o comando de terminal revisado)            | Define la topología real del proyecto, `.gitignore` y el estado inicial limpio en Git.                       |
| **Decidir políticas de seguridad, secretos y rutas**                                                      | Desarrollador / equipo                                             | Garantiza que no se versionen credenciales ni rutas absolutas de máquinas personales.                        |
| **Redactar borradores iniciales de `AGENTS.md`, `.github/copilot-instructions.md` e `*.instructions.md`** | Agente de Copilot (primero en modo planificación y luego editando) | Acelera la redacción coherente a partir de los requisitos del enunciado y la estructura del repo.            |
| **Detectar huecos, contradicciones o patrones `applyTo` incorrectos**                                     | Agente (análisis/revisión) + Desarrollador (validación final)      | El agente ayuda a cruzar reglas entre archivos; el humano verifica que encajan con la realidad del proyecto. |
| **Aprobar el *diff* y hacer el *commit* en Git**                                                          | Desarrollador / equipo                                             | Mantiene la trazabilidad y evita introducir reglas erróneas o duplicadas en `main`.                          |

---

## 1.2. Cómo hacerlo en VS Code + GitHub Copilot (paso a paso)

### 1. Prepara la estructura inicial del repositorio y el *commit* base

Antes de invocar al agente para redactar las reglas, ten lista la estructura de carpetas y el `.gitignore` en el espacio de trabajo:

```text
railpulse-analytics/
├── .github/
│   ├── copilot-instructions.md
│   └── instructions/
│       ├── pipelines.instructions.md
│       └── tests.instructions.md
├── .vscode/
│   └── settings.json
├── config/
│   └── schema_contracts.yaml
├── data/
│   ├── bronze/
│   ├── silver/
│   ├── gold/
│   ├── quarantine/
│   └── reports/
├── src/
│   ├── __init__.py
│   ├── ingestion/
│   ├── transform/
│   └── pipeline.py
├── tests/
├── AGENTS.md
├── .env.example
├── .gitignore
└── pyproject.toml

```

![Árbol del proyecto](imgs/01_arbol_proyecto.png)


Asegúrate de que `.gitignore` excluye `.env`, entornos virtuales, cachés (`__pycache__/`, `.pytest_cache/`) y contenidos generados en `data/` (excepto `.gitkeep` si quieres mantener las carpetas vacías), y haz un *commit* inicial limpio en `main` (o crea una rama `chore/base-instructions`).

Ejemplo del contenido de `.gitignore`
```
# Entornos virtuales y paquetes
.venv/
venv/
env/
ENV/
*.egg-info/
dist/
build/
.uv/

# Cachés y artefactos de Python / pytest / linters
__pycache__/
*.py[cod]
*$py.class
.pytest_cache/
.ruff_cache/
.mypy_cache/
coverage.xml
.coverage

# Secretos y configuración local del desarrollador
.env
.env.*
!.env.example
*.local

# Datos generados o de trabajo en el pipeline (conservando .gitkeep)
data/bronze/*
!data/bronze/.gitkeep
data/silver/*
!data/silver/.gitkeep
data/gold/*
!data/gold/.gitkeep
data/quarantine/*
!data/quarantine/.gitkeep
data/reports/*
!data/reports/.gitkeep

# Temporales y sistema operativo
*.log
*.tmp
*.bak
.DS_Store
Thumbs.db
```


### 2. Abre el panel de Chat de Copilot en VS Code y selecciona modo agente / planificación

1. Abre la vista de **Chat de GitHub Copilot** en VS Code (barra lateral o atajo correspondiente).
2. Selecciona el modo orientado a trabajo sobre el proyecto (**Agent** o modo de planificación equivalente disponible en tu versión de Copilot en VS Code).
3. Comprueba en el panel **Customizations** (si ya tienes alguna regla o herramienta activa) que no haya instrucciones antiguas en conflicto ni servidores MCP innecesarios para este paso inicial.

### 3. Delega primero la planificación (sin modificar ficheros todavía)

Pide al agente que inspeccione el árbol de carpetas actual y proponga un plan antes de tocar ningún archivo. Así verificas que ha entendido bien los nombres de rutas, el esquema de datos y las responsabilidades de cada fichero:

```text
Actúa en modo planificación: no edites ni crees archivos todavía.
Analiza la estructura actual de `railpulse-analytics` y propón un plan para redactar:
1. `AGENTS.md` (reglas operativas generales, arquitectura de carpetas, flujo de trabajo por fases, comandos de verificación y prohibición de secretos o rutas absolutas).
2. `.github/copilot-instructions.md` (convenciones de código Python, tipado, modularidad y criterios de revisión en PR).
3. `.github/instructions/pipelines.instructions.md` con `applyTo: "src/**/*.py"` (normalización a UTC, limpieza/cuarentena de registros inválidos, cálculo de retrasos, umbral de puntualidad `delay_minutes <= 5` y registro de métricas/controles).
4. `.github/instructions/tests.instructions.md` con `applyTo: "tests/**/*.py"` (pruebas deterministas con `pytest`, datos sintéticos pequeños y cobertura de casos límite).

Indica qué incluirá cada archivo y cómo evitar duplicaciones entre ellos.

```

A continuación puedes ver la salida que me ha generado:

![Planificación](imgs/02_planificacion.png)



### 4. Delega la creación/edición de los ficheros de instrucciones

Una vez revisado y ajustado el plan, cambia al modo **agente** y pídele que genere o actualice los archivos en el espacio de trabajo:

```text
Aplica el plan acordado y crea/actualiza `AGENTS.md`, `.github/copilot-instructions.md`,
`.github/instructions/pipelines.instructions.md` y `.github/instructions/tests.instructions.md`.
Mantén las reglas concisas, directas y sin contradicciones entre archivos.
```

En VS Code, el agente propondrá los cambios archivo por archivo con su previsualización/edición directa en el editor. 

Ejemplo de propuesta del fichero `AGENTS.md`

![Propuesta de AGENTS.md](imgs/03_agentsmd.png)


### 5. Revisa el *diff* en VS Code y haz el *commit* en Git

1. Abre la vista **Source Control** (Control de código fuente) en VS Code e inspecciona cada archivo modificado o creado.
2. Verifica tres cosas antes de aceptar:
    - Que los *globs* `applyTo` (`src/**/*.py` y `tests/**/*.py`) coinciden con las rutas reales del repositorio.
    - Que no hay rutas locales absolutas (como `/home/...` o `C:\...`), secretos ni instrucciones contradictorias.
    - Que cada archivo tiene un propósito claro y no es un muro de texto difícil de mantener.

3. Guarda los cambios y realiza un *commit* limpio en Git (por ejemplo, `chore(config): add AGENTS.md and scoped Copilot instructions`).



## 1.3. Cierre del Paso 1

Con este paso completado tendrás:

- El repositorio base inicializado y versionado en Git.
- Las reglas generales (`AGENTS.md` y `.github/copilot-instructions.md`) y específicas por ruta (`.github/instructions/*.instructions.md`) listas para guiar a todo el equipo.
