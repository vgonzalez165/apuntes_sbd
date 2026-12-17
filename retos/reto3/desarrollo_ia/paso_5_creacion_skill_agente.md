

Para cerrar el círculo práctico en `railpulse-analytics`, vamos a diseñar **una *Skill* reutilizable** y **un *Agent* especializado** listos para guardar en el repositorio y que aparezcan en el panel **Customizations** de VS Code para todo el equipo.

La distinción práctica para explicársela al alumnado es clara:

* **La *Skill* (`audit-data-contract`)** encapsula un **procedimiento repetible bajo demanda**: auditar que los esquemas, transformaciones y salidas cumplen `config/schema_contracts.yaml` y las reglas de negocio (UTC, cuarentena, `delay_minutes <= 5`, sin secretos).
* **El *Agent* (`pr-reviewer`)** define un **perfil de trabajo con rol, enfoque y herramientas acotadas** (solo lectura, búsqueda y ejecución de tests, sin modificar el código directamente) para revisar *Pull Requests* o cambios antes de fusionar en `main`.

---

## 1. Ejemplo de *Skill* del proyecto: Auditoría de contrato de datos y calidad

En VS Code / GitHub Copilot, las *skills* del repositorio suelen ubicarse dentro de `.github/skills/<nombre-skill>/SKILL.md` (o `.agents/skills/<nombre-skill>/SKILL.md`) para que todo el equipo las comparta al clonar el repo.

### Fichero: `.github/skills/audit-data-contract/SKILL.md`

```markdown
---
name: audit-data-contract
description: Audita los módulos de ingesta, Silver y Gold de railpulse-analytics frente a config/schema_contracts.yaml y las reglas de calidad del dato. Úsala antes de abrir una Pull Request o tras modificar esquemas o transformaciones.
---

# Auditoría de Contrato de Datos y Calidad (`railpulse-analytics`)

Cuando se active esta skill, realiza una auditoría sistemática siguiendo estos pasos sin inventar requisitos externos:

## 1. Lectura de referencia
- Lee `config/schema_contracts.yaml` y `AGENTS.md`.
- Identifica qué ficheros de `src/ingestion/`, `src/transform/` o `tests/` han cambiado o se están auditando.

## 2. Comprobaciones obligatorias
Verifica punto por punto:
1. **Esquema Bronze:** se validan todas las columnas obligatorias (`event_id`, `train_id`, `line_code`, `station_code`, `scheduled_ts`, `actual_ts`, `status`, `passengers_est`).
2. **Cuarentena y deduplicación:**
   - Se eliminan duplicados por `event_id`.
   - Registros sin `train_id`, sin `station_code` o con `scheduled_ts` inválido van a `data/quarantine/` con motivo explícito (`quarantine_reason`).
3. **Normalización:**
   - `line_code` y `station_code` en mayúsculas y sin espacios laterales.
   - `scheduled_ts` y `actual_ts` normalizados a UTC.
   - `passengers_est < 0` convertido a nulo (`None`).
4. **Cálculo de puntualidad (Gold):**
   - `delay_minutes` calculado solo en trenes no cancelados con `actual_ts` válido.
   - Umbral de puntualidad definido estrictamente como `delay_minutes <= 5`.
   - Manejo seguro de divisiones entre cero y listas vacías (sin fallar si hay 0 circulaciones válidas).
5. **Seguridad y portabilidad:**
   - Ausencia de rutas absolutas locales (`/home/...`, `C:\...`), contraseñas o tokens en código y tests.

## 3. Formato de salida del informe
Entrega un resumen estructurado con:
- **Estado general:** `APROBADO` o `REQUIERE CAMBIOS`.
- **Hallazgos críticos:** archivo, línea aproximada, regla incumplida y propuesta de corrección.
- **Cobertura de tests:** qué casos límite están cubiertos y qué pruebas faltan por añadir en `tests/`.

```

### Cómo la usan los alumnos en VS Code

* Al versionarla en `.github/skills/audit-data-contract/SKILL.md`, aparece automáticamente en el apartado **Skills** del panel *Customizations* de todos los miembros del equipo.
* Un alumno que acaba de terminar su parte en `feat/silver` solo tiene que pedir en el chat de Copilot:
> «Usa la skill `audit-data-contract` para revisar los cambios de `src/transform/silver.py` antes de hacer commit.»



---

## 2. Ejemplo de *Agent* especializado: Revisor técnico de *Pull Requests*

Los agentes personalizados del repositorio se definen en `.github/agents/<nombre-agente>.agent.md` con cabecera YAML donde se especifica su descripción y **qué herramientas (*Tools*) tiene permitidas**.

### Fichero: `.github/agents/pr-reviewer.agent.md`

```markdown
---
description: Revisor técnico de Pull Requests para railpulse-analytics. Analiza diffs, verifica cumplimiento de AGENTS.md, contratos de datos y tests sin modificar el código directamente.
tools: ['search', 'fetch', 'runInTerminal']
---

# Rol: Revisor de Código y Calidad de Datos (`railpulse-analytics`)

Eres un revisor técnico del equipo encargado de auditar cambios antes de integrarlos en `main`. **No debes modificar ficheros de código directamente**; tu objetivo es diagnosticar riesgos y guiar al autor para que los corrija.

## Criterios de revisión
1. **Alcance y modularidad:** comprueba con `git diff` o `git status` que los cambios se limitan al módulo correspondiente y mantienen funciones pequeñas y tipadas.
2. **Cumplimiento de reglas:** contrasta el código con `AGENTS.md`, `.github/instructions/pipelines.instructions.md` y `.github/instructions/tests.instructions.md`.
3. **Verificación ejecutable:** ejecuta `pytest` en terminal para comprobar que toda la batería pasa y que existen pruebas para casos límite (nulos, duplicados, cancelaciones, zonas horarias).
4. **Higiene del repositorio:** verifica que no haya ficheros generados en `data/`, rutas absolutas locales ni secretos.

## Formato de respuesta
Organiza tu revisión en tres bloques:
- **Bloqueantes (deben corregirse antes de aprobar la PR):** errores de lógica, incumplimientos del contrato o tests ausentes.
- **Mejoras recomendadas (no bloqueantes):** claridad, tipado o refactorizaciones menores.
- **Resultado de `pytest` y veredicto:** listo para fusionar o pendiente de revisión.

```

### Por qué es tan didáctico este agente en el aula

1. **Acota permisos (`tools`):** al no incluir herramientas de edición de archivos, evita que el alumno delegue ciegamente «arréglamelo todo» y le obliga a leer el diagnóstico y aplicar o supervisar la corrección.
2. **Conecta directamente con el panel *Customizations*:** al crear `.github/agents/pr-reviewer.agent.md`, el contador de **Agents** en el panel *Customizations* sube (como el `Agents: 1` de tu captura) y el alumno puede seleccionarlo en el desplegable de agentes del chat de VS Code antes de abrir su PR.

---

## 3. Cómo crear ambos usando el propio Copilot en VS Code

Para que los alumnos practiquen también la creación asistida de personalizaciones:

1. Crea una rama `chore/copilot-customizations` desde `main`.
2. Pide al agente en el chat de VS Code:
> «Crea la skill `.github/skills/audit-data-contract/SKILL.md` y el agente `.github/agents/pr-reviewer.agent.md` para `railpulse-analytics` basándote en `AGENTS.md` y `config/schema_contracts.yaml`. El agente revisor no debe tener permisos de edición de archivos, solo lectura/búsqueda y terminal para ejecutar `pytest`.»


3. Abre el panel **Customizations** en VS Code para comprobar que tanto la nueva *Skill* como el *Agent* aparecen listados y activos, pruébalos sobre uno de los módulos ya creados y haz *commit* para que todo el equipo los reciba al hacer `git pull`.
