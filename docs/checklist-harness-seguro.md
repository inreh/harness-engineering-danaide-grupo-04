# Checklist de harness seguro

Los controles que el harness del grupo hace cumplir, y dónde está cada uno. Es la plantilla del
enunciado del TFI (§3.2): la completa el grupo, y puede sumar filas.

La columna **Dónde está** apunta a algo concreto del repo: un archivo, un hook, un paso del pipeline,
una configuración del fork. Si un control solo está escrito en el `AGENTS.md`, es una instrucción:
decirlo así en «Cómo lo resolvemos».

La columna **Capa** dice dónde vive el control: regla (instrucción al agente), hook (frena en la
máquina de quien lo tiene), gate (frena el merge de cualquiera en CI) o persona.

| Control | Cómo lo resolvemos | Dónde está | Capa |
|---|---|---|---|
| Contexto que ve el agente | Los secretos salen del índice de Cursor y el agente no puede leer `.env`, claves, certificados, `secrets/` ni credenciales de herramientas, aunque los nombre. Ajustamos el hook para que también reconozca rutas de Windows desde cualquier sistema. | `.cursorignore`; `.cursor/hooks/contexto.py` (`beforeReadFile`, `failClosed: true`) | hook |
| Secretos fuera del repo | Los valores viven en un `.env` por máquina que no se commitea; el repo solo tiene `.env.example` sin valores. Gitleaks revisa toda la historia de la rama en cada PR. El agente no puede hacer `cat .env` por la terminal. | `.gitignore`; `.env.example`; job `secretos` de `.github/workflows/gates.yml`; `.cursor/hooks/comandos.py` | gate + hook |
| Datos personales y redacción | Datos sintéticos siempre. El nombre y el contacto de quien reporta no van a los logs: un hook propio niega que el agente escriba código que los loguee, y el mismo script corre como gate sobre `app/`. La anonimización al cerrar queda para MDA-3. | `constitution.md` (Seguridad y datos); `.cursor/hooks/datos_personales.py` (`preToolUse`, `failClosed: true`); job `datos-personales` del workflow | regla + hook + gate |
| Aislamiento de repositorio y entorno | Cada grupo trabaja en su fork y en una rama por fase (`MDA-n-...`); el agente no escribe código fuera de la rama de una fase. Los tests de la API van a correr contra PostgreSQL en Docker Compose. **Pendiente:** el compose todavía no existe; hoy los tests corren sobre el dominio en memoria. Responsable: _(completar)_. | Fork `inreh/harness-engineering-danaide-grupo-04`; `.cursor/hooks/spec_primero.py` | hook + persona |
| Niveles de permiso del agente | El agente nunca hace push a `main`, push forzado, `--no-verify`, `rm -rf`, `curl \| sh` ni lee `.env` por terminal. Cualquier otro push pide OK de la persona. El workflow corre con `contents: read`. | `.cursor/hooks/comandos.py` (`beforeShellExecution`, `failClosed: true`); `.cursor/rules/terminal.mdc` (instrucción); `permissions` en `gates.yml` | hook + regla |
| Revisión humana antes del merge | Otra persona del grupo revisa cada PR y el grupo lo mergea; antes de abrirlo se corre el subagente revisor. **Pendiente:** protección de `main` en el fork (PR obligatorio, 1 aprobación, gates requeridos). Hasta que esté, es un acuerdo del equipo. Responsable: _(completar)_. | `README.md` (Cómo arranca cada grupo); `.cursor/agents/revisor.md`; Settings → Branches del fork _(pendiente)_ | persona |
| Hooks y gates en CI | En cada PR y push a `main`: trazabilidad (fase tachada = un test por criterio), eval de specs, datos personales, secretos, tests y lint. Los hooks de seguridad fallan cerrado; `spec_primero` falla abierto porque es un freno de equipo. | `.github/workflows/gates.yml`; `.cursor/hooks.json` | gate + hook |
| Eval de la calidad del trabajo del agente | Rúbrica de 0 a 100 sobre cada spec (ids, EARS, tamaño, secciones, sin stack), umbral 70. Los dos specs actuales dan 100. **Pendiente:** el umbral y los chequeos no miden el código; la cobertura de 80% que pide la constitución no se mide en CI. Responsable: _(completar)_. | `evals/eval_spec.py`; job `eval-spec` del workflow | gate |

## Hallazgos de la corrida de gates

- Todos los gates en verde en local: eval 100/100 en los dos specs, trazabilidad sin fases tachadas,
  lint limpio, 71 tests.
- El hook `contexto` no reconocía `C:\repo\.env.local` fuera de Windows (`PurePath` no convierte `\`).
  Lo arreglamos normalizando las barras.
- El hook y el gate `datos_personales` miran línea por línea. No detectan un log partido en varias
  líneas, uno que pasa el dato por una variable intermedia ni uno que loguea el ticket entero
  (`log.info("%s", ticket)`). Es un freno para el error más común, no una garantía: la revisión del
  PR sigue mirando los logs. También frena logs legítimos que mencionan «nombre» (por ejemplo, el
  nombre de un archivo).
- Los hooks son de Cursor: quien trabaja con otro agente (por ejemplo, Claude Code) no los tiene.
  Para esas personas quedan los gates de CI.
- `.gitleaksignore` silencia un hallazgo de gitleaks en un commit viejo de `app/config.py`. Si fue
  una clave real, hay que rotarla: sacarla de la historia no alcanza.
- La constitución pide tests contra PostgreSQL y 80% de cobertura; el CI todavía no hace ninguna de
  las dos cosas.

La lente de la ISO/IEC 42001 ayuda a ordenar los controles. El checklist es de buenas prácticas:
queda fuera la política de IA o la auditoría.
