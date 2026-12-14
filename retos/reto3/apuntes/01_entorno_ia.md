```
------------- ESPECIALIZACIÓN EN INTELIGENCIA ARTIFICIAL Y BIG DATA -------------
---------------------------------------------------------------------------------

Módulo:                     SISTEMAS DE BIG DATA
Profesor:                   Víctor J. González
Unidad de Trabajo:          UT04. xxxx
Apartado:                   1.- xxxx
Resultados de aprendizaje:  ?
```


# 1.- Del autocompletado al flujo de trabajo agéntico en el proyecto

## 1.1.- Cambio de paradigma: de sugerir líneas a ejecutar tareas de ingeniería

Tradicionalmente, el uso de asistentes de inteligencia artificial en el editor se ha limitado al **autocompletado en línea** (*ghost text*) o a un **chat aislado** donde se copian y pegan fragmentos de código. Este enfoque resulta útil para resolver dudas sintácticas o escribir funciones pequeñas, pero presenta serias limitaciones en proyectos reales de **IA y Big Data**, donde los cambios rara vez afectan a un único archivo aislado.

En un proyecto real (por ejemplo, un *pipeline* de ingesta, limpieza y almacenamiento o un servicio de inferencia) modificar un esquema de datos implica tocar simultáneamente:

- El script de extracción o transformación (Python, PySpark, SQL).
- Los modelos de validación o contratos de datos (Pydantic, esquemas Avro/Parquet).
- Los archivos de configuración o despliegue (`docker-compose.yml`, variables de entorno).
- Los tests unitarios y de integración.

Con la integración de capacidades agénticas en **VS Code + GitHub Copilot**, el asistente deja de ser un mero predictor de texto para convertirse en un **agente de desarrollo** capaz de:

1. **Explorar el contexto del repositorio:** leer múltiples archivos, analizar dependencias, buscar referencias y consultar la estructura del proyecto.
2. **Planificar una solución:** descomponer un objetivo en pasos concretos antes de modificar el código.
3. **Editar varios archivos de forma coordinada:** proponer cambios coherentes entre lógica, configuración y pruebas.
4. **Interactuar con el entorno:** ejecutar comandos en la terminal (linters, tests, consultas, contenedores) y leer los mensajes de error o *logs* para corregir su propia propuesta.

La **idea clave** que te tiene que quedar es que el papel del desarrollador cambia de *escribir cada línea manualmente* a **especificar el problema con precisión, guiar la arquitectura, supervisar la ejecución y validar el resultado**.

| Dimensión          | Uso tradicional (Autocompletado / Chat básico)                       | Flujo de trabajo agéntico en el proyecto                                              |
| ------------------ | -------------------------------------------------------------------- | ------------------------------------------------------------------------------------- |
| **Alcance**        | Línea actual o fragmento pegado en el chat.                          | Múltiples archivos, módulos y configuraciones del repositorio.                        |
| **Contexto**       | Limitado al archivo abierto o a lo que el usuario copia.             | Acceso estructurado al árbol de ficheros, historial, terminal y herramientas (MCP).   |
| **Ejecución**      | El usuario copia el código, lo ejecuta y pega los errores de vuelta. | El agente edita ficheros, lanza tests o comandos y analiza la salida directamente.    |
| **Rol del equipo** | Productividad individual al teclear.                                 | Estandarización de criterios, automatización de tareas y revisión técnica compartida. |



## 1.2.- Ciclo práctico de trabajo en un proyecto real

Para evitar que el agente genere código desordenado, invente dependencias o rompa partes funcionales del sistema, el trabajo en el proyecto debe seguir un ciclo iterativo en cuatro fases:

### Fase 1: Preparar el contexto y las reglas del repositorio

Antes de pedir ninguna funcionalidad, el entorno debe contener las normas básicas del proyecto (convenciones de estilo, estructura de carpetas, versiones de librerías, contrato de datos y comandos de verificación).

Si el repositorio carece de contexto claro, el agente tomará decisiones arbitrarias (por ejemplo, usar `pandas` cuando el proyecto exige `polars` o `pyspark`, o guardar credenciales directamente en el código).

En trabajo en equipo, esta fase garantiza que todos los integrantes partan de las mismas reglas desde el primer *commit*.

### Fase 2: Planificar y acotar antes de modificar código

Ante una tarea compleja (por ejemplo, *añadir validación de calidad de datos antes de escribir en la capa Silver*), no conviene pedir directamente la implementación completa. Primero se solicita un **plan técnico**:

- Qué archivos se van a crear o modificar.
- Qué dependencias o esquemas intervienen.
- Qué casos límite o errores deben contemplarse.
- Qué pruebas confirmarán que la tarea está terminada.

Revisar y ajustar el plan lleva menos de dos minutos y evita tener que descartar cientos de líneas de código mal enfocadas.

### Fase 3: Ejecución iterativa en bloques pequeños

Una vez aprobado el enfoque, se solicita la implementación por **incrementos pequeños y verificables** (un módulo, un *endpoint* o una transformación concreta cada vez):

1. El agente propone los cambios sobre los archivos implicados.
2. Ejecuta (o el desarrollador ejecuta) la batería de pruebas, *linters* o un lote de datos de muestra.
3. Si aparecen errores en la salida de terminal o en los *logs*, se aportan al agente para que ajuste la solución sobre la causa real, sin parches improvisados.

### Fase 4: Revisión humana, control de cambios y cierre en Git

Ningún cambio generado por el agente pasa directamente a la rama principal sin pasar por un filtro técnico:

1. **Inspección del *diff*:** revisar línea por línea qué se ha añadido, modificado o eliminado.
2. **Limpieza:** eliminar archivos temporales, *logs* de prueba o código muerto que el agente haya podido dejar durante la depuración.
3. **Verificación funcional:** comprobar que los tests pasan y que se cumplen los requisitos del módulo.
4. **Commit atómico y descriptivo:** registrar el cambio en Git con un mensaje claro que explique *qué* se ha hecho y *por qué*.



## 1.3.- Buenas prácticas de ingeniería con agentes de IA

El uso de agentes acelera enormemente la escritura de código, pero también multiplica la velocidad a la que se puede introducir **deuda técnica** si no se trabaja con disciplina.

### 1. Redactar especificaciones verificables, no deseos vagos

Un *prompt* ambiguo produce resultados impredecibles. Siempre que se delegue una tarea, conviene indicar: **entrada, transformación/lógica esperada, salida, restricciones y criterio de validación**.

* **Ejemplo poco efectivo:**
> «Hazme un script para limpiar los datos de sensores y guardarlos.»


* **Ejemplo orientado a ingeniería:**
> «Crea el módulo `src/pipelines/clean_sensors.py` que lea los ficheros Parquet de `data/raw/sensors/` usando PySpark. Debe descartar registros con `device_id` nulo, convertir `timestamp` a UTC (`ISO-8601`), filtrar valores de temperatura fuera del rango `[-40, 85]` registrando los descartes en un contador de métricas, y escribir el resultado particionado por `date` en `data/silver/sensors/`. Añade tests unitarios con `pytest` en `tests/test_clean_sensors.py` cubriendo registros válidos, nulos y fuera de rango.»



### 2. Mantener un punto de control limpio en Git

Antes de lanzar una sesión agéntica que vaya a modificar múltiples archivos, el árbol de trabajo de Git debe estar limpio (`git status` sin cambios pendientes sin guardar). De este modo se distingue con exactitud qué ha modificado el agente frente al trabajo previo y si una iteración toma mal camino, se puede revertir el estado en segundos (`git checkout` / `git restore`) sin perder trabajo válido.


### 3. No delegar decisiones críticas sin supervisión

En proyectos de datos e IA existen aspectos donde un error sutil tiene un impacto grave y donde el criterio del ingeniero es insustituible:

- **Diseño de arquitectura y particionado:** elegir claves de partición, formatos de almacenamiento o estrategias de indexación según el volumen y patrón de consulta real.
- **Semántica del negocio y calidad del dato:** decidir si un valor anómalo debe imputarse, descartarse o detener el *pipeline*.
- **Seguridad y privacidad:** gestión de secretos, permisos de acceso, anonimización de datos personales y exposición de puertos o servicios.
- **Rendimiento y costes:** evitar operaciones costosas innecesarias (como `collect()` masivos en Spark, *cross joins* accidentales o llamadas redundantes a APIs externas).

### 4. Comprensión obligatoria del código integrado

En un entorno profesional y en el trabajo en equipo del curso, **el autor del *commit* o *Pull Request* es el responsable íntegro del código**, independientemente de cuánto haya asistido Copilot en su redacción. Todo integrante del equipo debe ser capaz de explicar:

- Por qué el código está estructurado así.
- Qué hace cada función o consulta crítica.
- Cómo se comporta ante datos erróneos o vacíos.



## 1.4. Actividad práctica sugerida (toma de contacto)

Para interiorizar este flujo antes de configurar reglas avanzadas, cada equipo puede realizar este ejercicio breve sobre un repositorio de ejemplo:

1. **Preparar el estado inicial:** partir de un repositorio limpio en Git con un script básico de carga de datos (CSV a Parquet) y un conjunto de datos pequeño con algunos errores intencionados (fechas mal formateadas, duplicados y valores nulos).
2. **Fase de planificación:** pedir a Copilot en modo agente que analice el repositorio y proponga un plan (sin editar archivos todavía) para añadir validación de esquema y generación de un informe de calidad en JSON.
3. **Discusión en equipo:** revisar el plan propuesto, detectar qué casos no ha tenido en cuenta y ajustar las condiciones antes de dar luz verde.
4. **Ejecución y prueba:** autorizar la creación del módulo y de los tests, ejecutar `pytest` desde la terminal integrada y comprobar la salida.
5. **Auditoría del *diff*:** revisar todos los cambios generados en la vista de Control de Código Fuente de VS Code, corregir cualquier detalle innecesario y realizar un *commit* limpio.





# 2.- Ficheros de configuración y jerarquía de instrucciones

## 2.1.- Por qué configurar instrucciones en el repositorio

Cuando varios desarrolladores utilizan GitHub Copilot en el mismo repositorio, depender de que cada persona escriba *prompts* completos desde cero genera inconsistencias: un archivo usa un estilo de tipado distinto, otro mezcla librerías no aprobadas o se omiten comprobaciones de esquema.

Los **ficheros de instrucciones** permiten fijar el contexto permanente del proyecto en el propio código fuente. Así, el agente lee automáticamente esas directrices al planificar, editar ficheros o ejecutar comandos, logrando que el código generado encaje mejor con la arquitectura y los estándares del equipo.


## 2.2. Ficheros principales: `AGENTS.md` y `.github/copilot-instructions.md`

En un repositorio de software, datos o IA suelen convivir dos niveles de instrucciones de alcance general en el proyecto:

| Fichero                               | Ubicación habitual                                       | Propósito principal                                                                                                                                | Ventaja en equipos                                                                                                                          |
| ------------------------------------- | -------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- |
| **`AGENTS.md`**                       | Raíz del repositorio (y opcionalmente en subdirectorios) | Definir cómo deben trabajar los agentes en el proyecto: convenciones, arquitectura, comandos de verificación, restricciones y límites operativos.  | Es un estándar legible y claro para agentes de codificación; facilita compartir reglas de trabajo entre herramientas y perfiles del equipo. |
| **`.github/copilot-instructions.md`** | Dentro de `.github/` en la raíz                          | Establecer directrices específicas de GitHub Copilot para el repositorio (stack, estilo de código, estructura de carpetas, criterios de revisión). | Vive junto a la configuración de GitHub del proyecto y se versiona de forma natural en el repositorio.                                      |

### Qué incluir y qué evitar en las instrucciones generales

**Conviene incluir:**

- **Stack y versiones clave:** lenguajes, *frameworks*, motores de procesamiento o librerías permitidas y prohibidas (por ejemplo, usar `pytest` para pruebas o evitar descargar datasets grandes en rutas sin versionar).
- **Arquitectura y organización:** qué contiene cada carpeta (`src/`, `pipelines/`, `schemas/`, `tests/`, `docker/`, etc.) y dónde colocar cada tipo de cambio.
- **Comandos habituales de trabajo y verificación:** cómo ejecutar linters, formateadores, tests o comprobaciones de calidad.
- **Reglas de calidad de datos y seguridad:** validación de esquemas, manejo de valores nulos o zonas horarias, y prohibición estricta de incluir secretos, tokens o datos sensibles en código o *prompts*.

**Conviene evitar:**

- **Reglas que ya impone un formateador o *linter*:** por ejemplo, detallar sangría de espacios o longitud exacta de línea cuando ya existe una configuración automática (`ruff`, `black`, `flake8`, `eslint`, etc.). Es más limpio delegar el formato a la herramienta y pedir al agente que la ejecute.
- **Párrafos kilométricos o contradictorios:** si un archivo mezcla decenas de excepciones o contradice a otro, el agente puede ignorar detalles importantes. Mejor frases directas, concretas y verificables.
- **Información volátil o duplicada:** si un dato cambia constantemente (como el estado de una tarea), pertenece al tablero o a la incidencia, no a las reglas estáticas del repositorio.

### Ejemplo orientativo de `AGENTS.md` para un proyecto de datos / IA

```markdown
# AGENTS.md

## Contexto del proyecto
Proyecto colaborativo de procesamiento de datos e IA. Prioriza código modular,
tipado claro, reproducibilidad y pruebas automatizadas.

## Estructura del repositorio
- `src/ingestion/`: conectores y lectura de fuentes brutas.
- `src/transform/`: limpieza, normalización y transformaciones de datos.
- `src/models/` o `src/inference/`: entrenamiento, evaluación o inferencia.
- `tests/`: pruebas unitarias y de validación con `pytest`.

## Reglas de trabajo para el agente
1. Antes de editar varios archivos en una tarea compleja, propón un plan breve.
2. Mantén los cambios acotados al módulo o tarea solicitada; no reformatees código ajeno.
3. No escribas credenciales, claves API ni rutas absolutas de máquinas personales.
4. Al terminar cambios de código, ejecuta las pruebas relevantes y resume el resultado.

## Verificación
- Pruebas: `pytest`
- Estilo/análisis: ejecuta los comprobadores configurados en el proyecto si existen.
```



## 2.3.- Instrucciones específicas por ruta o tarea (`.github/instructions/*.instructions.md`)

No todos los archivos de un proyecto requieren las mismas reglas. Una prueba unitaria en `tests/` tiene necesidades distintas a un *script* de transformación en `src/transform/` o a un manifiesto de despliegue.

Para esos casos se emplean archivos de instrucciones acotados (por ejemplo, en `.github/instructions/*.instructions.md`), que permiten asociar reglas a **patrones de archivos o rutas concretas** (mediante metadatos como `applyTo` en la cabecera YAML del archivo, cuando el formato lo soporta).

### Ejemplos de especialización por ruta

- **`tests.instructions.md` (`applyTo: "tests/**/*.py"`):** exigir pruebas deterministas, uso de *fixtures* o datos sintéticos pequeños, cobertura de casos límite (entradas vacías, nulos, formatos inválidos) y ausencia de llamadas de red reales.
- **`pipelines.instructions.md` (`applyTo: "src/pipelines/**/*.py"`):** exigir validación explícita de esquema/columnas antes de escribir, registro de métricas o conteos de registros descartados, y funciones puras o fáciles de probar.
- **`infra.instructions.md` (`applyTo: "**/docker-compose*.yml"`):** exigir variables de entorno parametrizadas, ausencia de secretos hardcodeados y comprobaciones de salud o puertos coherentes.



## 2.4.- Precedencia, mantenimiento y depuración en equipo

### Precedencia y resolución de conflictos

Cuando existen reglas a distintos niveles (reglas generales del repositorio, instrucciones específicas por ruta y peticiones puntuales en el *prompt*):

1. Las **instrucciones específicas** suelen afinar o completar las reglas generales para los archivos a los que aplican.
2. La **petición concreta de la tarea** define el objetivo puntual, pero no debería saltarse restricciones de seguridad o calidad establecidas para el proyecto.
3. Si dos archivos de instrucciones se contradicen, el agente puede aplicar un criterio ambiguo. **La regla de oro en equipo es evitar contradicciones explícitas** y mantener una única fuente de verdad para cada norma.

### Mantenimiento junto al código

Las instrucciones envejecen rápido si no evolucionan con el proyecto:

- Si el equipo cambia de librería, reestructura carpetas o añade un nuevo paso de validación, debe actualizar `AGENTS.md` o la instrucción correspondiente **en la misma rama o *Pull Request*** donde cambia la arquitectura.
- Tratar las instrucciones como documentación viva evita que el agente siga generando código basado en decisiones antiguas.

### Depuración rápida cuando el agente «no hace caso»

Si el agente parece ignorar una regla del repositorio, conviene revisar en orden:

1. **Ruta y nombre del fichero:** comprobar que está en la ubicación esperada y bien escrito.
2. **Alcance del patrón (`applyTo`):** verificar que el glob coincide con los archivos que el agente está tocando.
3. **Claridad y ambigüedad:** comprobar si la instrucción es demasiado vaga (por ejemplo, *«hazlo bien y rápido»*) o si compite con una orden contradictoria en el *prompt*.
4. **Tamaño del contexto:** si hay demasiadas instrucciones extensas cargadas a la vez, las reglas más críticas pueden perder peso; conviene priorizar y resumir.





# 3.- El panel *Customizations*

## 3.1.- Personalizaciones de Copilot en Visual Studio Code

El panel **Customizations** centraliza las extensiones y mecanismos de personalización que moldean cómo trabaja el agente de GitHub Copilot en el entorno o espacio de trabajo. En lugar de tener reglas, herramientas y comportamientos dispersos en distintos menús o archivos sin visibilidad, este panel permite inspeccionar y gestionar qué piezas están activas en el contexto actual.

![Customizations](customizations.png)



En proyectos de **IA y Big Data**, entender este panel es clave por dos motivos:

1. **Control y reproducibilidad:** saber qué capacidades tiene disponibles el agente (por ejemplo, si dispone de servidores MCP activos, qué *skills* están cargadas o qué herramientas puede invocar) evita comportamientos inesperados durante el desarrollo.
2. **Arquitectura modular:** no todo debe meterse en un *prompt* largo ni en un único fichero de instrucciones; cada mecanismo cumple una función distinta según el tipo de tarea o automatización.


## 3.2. Desglose de cada elemento de la imagen

El menú de **Customizations** está dividido en una sección superior de exploración y configuración de capacidades, una sección intermedia con los componentes principales y una sección inferior de migración:

- **Browse:** vista general para explorar, buscar y administrar las personalizaciones disponibles en el entorno, facilitando localizar rápidamente qué elementos existen y su estado.
- **Plugins:** paquetes reutilizables que agrupan múltiples piezas de personalización (como *skills*, agentes, *hooks* o servidores MCP) bajo una misma unidad distribuible, pensados para aportar capacidades completas a un dominio o flujo de trabajo.
- **Canvases:** espacios o superficies interactivas de trabajo para redactar, estructurar o iterar sobre contenidos o borradores de forma más visual y continua que en un chat lineal.
- **MCP Servers:** conexiones configuradas mediante *Model Context Protocol* para que el agente consulte o interactúe con herramientas, servicios o fuentes de datos externas de forma estructurada (por ejemplo, bases de datos, documentación, repositorios o entornos del proyecto).
- **Skills:** capacidades o flujos reutilizables encapsulados para tareas repetitivas o especializadas, que permiten invocar procedimientos concretos sin reescribir largas instrucciones cada vez.
- **Instructions:** acceso centralizado a las instrucciones y reglas que guían el comportamiento del modelo y del agente (tanto de espacio de trabajo como específicas).
- **Agents:** definiciones de agentes especializados con un rol, propósito o configuración particular (por ejemplo, enfocados en planificación, revisión de código o ejecución de tareas acotadas).
- **Hooks:** puntos de enganche o automatizaciones vinculadas a eventos del flujo o de la sesión para ejecutar acciones o comprobaciones de manera sistemática.
- **Tools:** el inventario de herramientas concretas que el agente puede utilizar (operaciones sobre archivos, búsqueda, terminal, capacidades aportadas por MCP o extensiones, etc.), incluyendo el control sobre qué herramientas están habilitadas.
- **Migrations:** utilidad para asistir en la migración o actualización de configuraciones o formatos previos hacia la estructura actual del entorno.




## 3.3. Cómo distinguir cuándo usar cada pieza

Cuando necesites resolver una necesidad en el proyecto, la duda habitual es si crear una **Instruction**, una **Skill**, un **Agent**, un **MCP Server** o un **Hook**:

| Elemento         | ¿Para qué sirve principalmente?                                                                               | Ejemplo aplicado a IA / Big Data                                                                                       |
| ---------------- | ------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------- |
| **Instructions** | Reglas persistentes de estilo, arquitectura, convenciones y restricciones del proyecto o de ciertas rutas.    | Exigir esquemas validados, tipado o comandos de `pytest` y evitar secretos en el código.                               |
| **Skills**       | Procedimientos o tareas reutilizables paso a paso que se activan cuando toca ejecutar ese flujo.              | Preparar un *dataset* de prueba, auditar una transformación o generar la documentación de un *pipeline*.               |
| **Agents**       | Perfiles de trabajo diferenciados cuando conviene separar roles o alcances (p. ej., revisar vs. implementar). | Un agente centrado en auditoría de calidad/seguridad y otro centrado en implementación de módulos.                     |
| **MCP Servers**  | Conectar el agente con sistemas externos o fuentes estructuradas fuera de los archivos locales.               | Consultar esquemas de una base de datos, inspeccionar documentación técnica o interactuar con un servicio del entorno. |
| **Hooks**        | Ejecutar acciones o controles ligados a eventos del ciclo de trabajo de forma consistente.                    | Lanzar validaciones o comprobaciones automáticas asociadas a eventos del flujo de trabajo.                             |
| **Tools**        | Determinar el catálogo de acciones operativas disponibles para el agente y qué herramientas puede usar.       | Limitar o habilitar lectura/escritura, ejecución en terminal o herramientas de servidores MCP.                         |
| **Plugins**      | Empaquetar y compartir un conjunto coherente de *skills*, agentes, *hooks* o MCPs.                            | Distribuir un paquete de utilidades de ingeniería de datos para varios proyectos o equipos.                            |
| **Canvases**     | Iterar de forma interactiva sobre un documento, diseño o borrador estructurado.                               | Refinar un borrador de arquitectura, especificación de datos o guion técnico paso a paso.                              |













# 4.- Colaboración en equipo y sincronización del entorno

## 4.1.- Configuración compartida vs. configuración personal

Cuando varios integrantes trabajan en un mismo proyecto, el primer paso es distinguir qué parte de la configuración de VS Code y GitHub Copilot pertenece al **repositorio del equipo** (versionado en Git) y qué parte pertenece al **entorno local de cada persona**.

| Ámbito                  | Qué incluye                                                                                                                                                                                                                                                  | Dónde vive                                                                | Gestión recomendada                                                                                           |
| ----------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------- |
| **Compartido (Equipo)** | `AGENTS.md`, `.github/copilot-instructions.md`, `.github/instructions/*.instructions.md`, *skills* y agentes del proyecto, configuración portátil de servidores MCP (`.vscode/mcp.json`) y ajustes comunes del espacio de trabajo (`.vscode/settings.json`). | Dentro del repositorio Git del proyecto.                                  | Versionado en Git, revisado mediante *Pull Requests* y mantenido por todo el equipo.                          |
| **Personal (Local)**    | Credenciales, tokens, variables de entorno locales (`.env`), rutas específicas de cada máquina, extensiones personales o *plugins* individuales no exigidos por el proyecto.                                                                                 | Perfil de usuario de VS Code o ficheros ignorados por Git (`.gitignore`). | Nunca se sube al repositorio; se documenta qué variables necesita cada integrante mediante un `.env.example`. |

### Por qué es crítica esta separación

Si subes rutas locales (`C:\Users\nombre\...` o `/home/usuario/...`) dentro de la configuración compartida de MCP o en las instrucciones, **romperás el entorno de tus compañeros**.

Si cada integrante mantiene sus propias reglas de estilo o validación sin compartirlas en el repositorio, el código del proyecto acabará fragmentado en estilos incompatibles.


## 4.2.- Consistencia entre integrantes y entornos

Para que todos los miembros del equipo obtengan comportamientos coherentes del agente sin depender de configuraciones manuales repetitivas, conviene estandarizar tres pilares:

### 1. Contratos y convenciones explícitas en el repositorio

- Definir desde el inicio la estructura de carpetas, los esquemas de entrada/salida entre módulos (**contratos de datos**) y los comandos de verificación en `AGENTS.md` o `.github/copilot-instructions.md`.
- Cuando cada integrante trabaja en una fase o módulo distinto (por ejemplo, ingesta, transformación, modelado o visualización), los **contratos de datos** actúan como frontera clara: el agente de quien desarrolla la transformación sabe exactamente qué esquema produce la ingesta y qué espera el módulo siguiente.

### 2. Servidores MCP y herramientas portables

Si el equipo utiliza servidores MCP compartidos (por ejemplo, para consultar una base de datos de desarrollo o documentación), su configuración en el repositorio debe usar **rutas relativas al proyecto** (`${workspaceFolder}`) y **variables de entorno** para credenciales o puertos.

Conviene documentar en el `README.md` qué servidores MCP o extensiones recomienda el proyecto y qué requisitos previos necesita cada equipo local (por ejemplo, tener levantado el stack de Docker Compose).

### 3. Automatización y validación compartida (*Hooks* y *linters*)

Apoyarse en herramientas deterministas del proyecto (`pytest`, `ruff`, validación de esquemas o *hooks* de pre-commit / eventos de sesión) reduce la variabilidad entre desarrolladores: aunque dos integrantes redacten *prompts* distintos, el código debe superar exactamente los mismos controles antes de integrarse.



## 4.3.- Flujo de trabajo colaborativo con Git y Pull Requests

El uso intensivo de Copilot acelera la generación de código, lo que hace aún más importante mantener un flujo de Git ordenado cuando varias personas trabajan en paralelo:

### 1. Trabajo por ramas y módulos/fases

Cada fase, módulo o funcionalidad se desarrolla en una **rama dedicada** (`feat/ingesta-aemet`, `feat/validacion-silver`, `fix/esquema-parquet`) a partir de `main`.

Se evitan ediciones simultáneas masivas sobre los mismos archivos base; si dos módulos comparten esquemas o utilidades comunes, se acuerda primero su interfaz.

### 2. Revisiones cruzadas (*Code Review*) antes de integrar en `main`


Toda *Pull Request* (PR) debe ser revisada por al menos otro miembro del equipo antes de fusionarse.

El revisor no solo comprueba que los tests pasan, sino que verifica:

- Que el código cumple las reglas de `AGENTS.md` y los contratos de datos acordados.
- Que el agente no ha introducido dependencias innecesarias, código duplicado ni cambios fuera del alcance del módulo.
- Que el autor de la PR entiende y puede explicar cada bloque de lógica añadido.



### 3. Uso de agentes o *skills* como apoyo a la revisión

Antes de abrir una PR, el desarrollador puede lanzar un agente o *skill* de revisión sobre su propio *diff* para detectar problemas habituales (variables sin usar, falta de manejo de nulos, ausencia de tests o incumplimiento de convenciones).


Este paso filtra errores evidentes y permite que la revisión entre compañeros se centre en la arquitectura y la lógica de negocio.

### 4. Evolución conjunta de `AGENTS.md` y resolución de conflictos

Si durante el desarrollo de un módulo el equipo decide cambiar una convención (por ejemplo, adoptar un nuevo formato de fechas, cambiar una librería o añadir un directorio), **el cambio en `AGENTS.md` o en `.github/instructions/` viaja en la misma PR**.

Si surgen conflictos en `AGENTS.md` al integrar dos ramas, el equipo los resuelve de forma consensuada asegurando que no queden reglas duplicadas o contradictorias.



## 4.4.- Seguridad y gestión de secretos en equipo

Al trabajar con agentes conectados a archivos, terminal y servidores MCP, la gestión de información sensible requiere reglas estrictas en todo el equipo:

1. **Cero secretos en el repositorio y en las instrucciones:** nunca incluir contraseñas, tokens de API, cadenas de conexión con credenciales ni claves privadas en `AGENTS.md`, `.github/instructions/`, `.vscode/mcp.json` ni en comentarios del código.
2. **Plantilla `.env.example` versionada y `.env` ignorado:** el repositorio incluye un `.env.example` con los nombres de las variables necesarias (sin valores reales), mientras que `.env` figura siempre en `.gitignore`.
3. **Cuidado con los datos reales en contexto:** evitar subir al repositorio *datasets* pesados o ficheros con datos personales reales; trabajar con muestras sintéticas o anonimizadas pequeñas para desarrollo y pruebas.
4. **Revisión de permisos de herramientas y MCP:** antes de aprobar comandos en terminal o llamadas a servidores MCP externos (especialmente si tienen permisos de escritura sobre bases de datos o servicios), revisar qué operación va a ejecutar el agente.



## 4.5.- Checklist rápido de sincronización para equipos

Antes de empezar a desarrollar funcionalidades en grupo, el equipo debería verificar estos 5 puntos:

- [ ] Existe un `AGENTS.md` (o `.github/copilot-instructions.md`) claro y consensuado en la raíz del repositorio.
- [ ] Ningún archivo versionado contiene rutas absolutas locales ni credenciales.
- [ ] `.gitignore` bloquea `.env`, entornos virtuales, cachés y *datasets* locales pesados.
- [ ] Todos los integrantes pueden clonar el repositorio, configurar su `.env` desde `.env.example` y ejecutar la batería base de tests sin pasos ocultos.
- [ ] El equipo tiene definido quién lidera cada módulo/fase y cómo se revisan las *Pull Requests* antes de integrar en `main`.




# 5.- Aplicación práctica en proyectos de IA / Big Data y evaluación

## 5.1. Plantilla base recomendada para los equipos

Para arrancar un proyecto de IA o Big Data con VS Code + GitHub Copilot sin perder tiempo en configuraciones improvisadas, cada equipo puede partir de una estructura mínima estandarizada en su repositorio:

```text
proyecto-datos-ia/
├── .github/
│   ├── copilot-instructions.md
│   └── instructions/
│       ├── pipelines.instructions.md
│       └── tests.instructions.md
├── .vscode/
│   ├── mcp.json
│   └── settings.json
├── config/
│   └── schema_contracts.yaml
├── data/
│   └── sample/
├── src/
│   ├── ingestion/
│   ├── transform/
│   └── models/
├── tests/
├── AGENTS.md
├── .env.example
├── .gitignore
└── pyproject.toml
```

### Función de cada pieza en la plantilla

- **`AGENTS.md` y `.github/copilot-instructions.md`:** fijan el stack, el flujo de trabajo agéntico (planificar antes de cambios amplios, mantener *diffs* acotados, no incluir secretos) y los comandos base de verificación.
- **`.github/instructions/*.instructions.md`:** especializan las reglas según el tipo de archivo (`pipelines.instructions.md` para calidad de datos, trazabilidad y manejo de nulos/zonas horarias; `tests.instructions.md` para pruebas deterministas y casos límite).
- **`.vscode/mcp.json` y `.vscode/settings.json`:** comparten configuraciones portables del entorno y servidores MCP (usando rutas relativas y variables de entorno, nunca rutas locales absolutas ni credenciales).
- **`config/schema_contracts.yaml` y `data/sample/`:** ofrecen contratos de datos claros y muestras pequeñas/sintéticas para desarrollar y probar sin depender de ficheros pesados ni datos sensibles.
- **`.env.example` y `.gitignore`:** documentan las variables necesarias y evitan versionar secretos, entornos virtuales, cachés o salidas grandes.


## 5.2. Dinámica de trabajo por módulos/fases y autoría

Cuando el equipo organiza el desarrollo por **fases o módulos** (por ejemplo, ingesta, transformación/almacenamiento, modelado/analítica o despliegue), asignando un **responsable de cada apartado** mientras todos colaboran y mantienen el tablero actualizado:

- **Responsable de fase o módulo:** coordina el alcance de su apartado, verifica que se respetan los contratos de entrada/salida con el resto del pipeline y valida que los cambios integrados mantienen la coherencia del módulo.
- **Desarrollo compartido:** varios miembros pueden aportar código, pruebas o mejoras en distintos módulos, apoyándose en Copilot para acelerar tareas repetitivas y explorar soluciones.
- **Autoría y defensa técnica:** usar Copilot no diluye la responsabilidad individual. Cada integrante debe poder explicar cómo funcionan los módulos o cambios en los que ha participado, qué decisiones técnicas se tomaron y cómo se validaron los resultados.



## 5.3. Criterios y enfoque de evaluación en el curso

En proyectos asistidos por IA, evaluar únicamente el código final entregado es insuficiente porque un agente puede redactar estructuras correctas en apariencia que el alumno no comprenda o que fallen ante datos reales. Conviene combinar varios criterios complementarios:

| Criterio de evaluación                      | Qué se observa en el proyecto y en el equipo                                                                                                          | Evidencia práctica                                                          |
| ------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------- |
| **Calidad de configuración y contexto**     | Claridad, precisión y mantenimiento de `AGENTS.md`, instrucciones por ruta y configuración portátil (sin secretos ni rutas rotas).                    | Ficheros en el repositorio actualizados junto con los cambios del proyecto. |
| **Ingeniería de datos / IA y verificación** | Validación de esquemas, manejo de nulos/errores, reproducibilidad, eficiencia básica y pruebas automatizadas.                                         | Tests ejecutables, *logs*/métricas claras y ausencia de fallos silenciosos. |
| **Colaboración y gestión en Git**           | Trabajo en ramas, *commits* claros, revisiones cruzadas reales entre compañeros y resolución limpia de conflictos.                                    | Historial de Git y *Pull Requests* con revisiones sustantivas.              |
| **Comprensión y defensa individual**        | Capacidad de cada alumno para explicar el diseño, leer un *diff*, depurar un fallo o modificar una parte del código sin depender ciegamente del chat. | Defensa del proyecto, revisión de código o prueba práctica individual.      |



## 5.4. Errores frecuentes en equipo y cómo prevenirlos

1. **Instrucciones infladas o contradictorias:** copiar reglas enormes de internet o dejar normas opuestas entre `AGENTS.md` y ficheros específicos. *Prevención:* mantener reglas cortas, concretas y revisadas en PR.
2. **Rutas absolutas o secretos en archivos compartidos:** subir configuraciones con rutas de un ordenador concreto o claves de API. *Prevención:* auditar el *diff* antes de cada *commit* y usar `.env.example`.
3. **Delegar todo el módulo de golpe:** pedir al agente que construya varias etapas completas sin revisar planes ni pruebas intermedias. *Prevención:* avanzar por tareas acotadas y validar en cada paso.
4. **Aprobar *Pull Requests* «por trámite»:** fusionar cambios generados con IA sin leer el *diff* ni probar el módulo. *Prevención:* revisar lógica, alcance y casos límite antes de aprobar.
5. **Desconectar la documentación del código:** cambiar esquemas, nombres de carpetas o comandos y dejar `AGENTS.md` o el `README.md` desactualizados. *Prevención:* exigir actualizar las instrucciones relevantes en la misma entrega.

