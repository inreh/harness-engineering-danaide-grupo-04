# Backlog

Fases en orden de implementación. Una historia por fase. Se revisa entre fase y fase.
La fase en curso es la primera casilla sin marcar.

- [ ] [MDA-1](../README.md#historias-cargadas-en-jira) Crear y consultar tickets → [spec](001-tickets/spec.md)
- [ ] [MDA-9](../README.md#historias-cargadas-en-jira) Responder tickets: registrar la primera respuesta
- [ ] [MDA-3](../README.md#historias-cargadas-en-jira) Cerrar tickets y anonimizar nombre y contacto
- [ ] [MDA-4](../README.md#historias-cargadas-en-jira) SLA por prioridad: vencimientos de primera respuesta y de resolución
- [ ] [MDA-5](../README.md#historias-cargadas-en-jira) Escalar de nivel (1, 2 y 3)
- [ ] [MDA-6](../README.md#historias-cargadas-en-jira) SLA vencido: marcar el ticket y escalarlo
- [ ] [MDA-8](../README.md#historias-cargadas-en-jira) Listar y filtrar tickets → [spec](002-listado/spec.md)
- [ ] [MDA-2](../README.md#historias-cargadas-en-jira) Asignar tickets
- [ ] [MDA-7](../README.md#historias-cargadas-en-jira) Reportes para operaciones: abiertos por nivel y cumplimiento de SLA

## Por qué este orden (replanning hacia MDA-6, 2026-12-18)

- No se tacha ninguna fase: ninguna tiene código mergeado con un test por criterio.
- MDA-9 sale de partir MDA-2: sin responder, ningún ticket puede cumplir su SLA de primera respuesta.
- MDA-3 sube antes de MDA-4: sin cerrar, ningún ticket puede cumplir su SLA de resolución. Va entera
  porque la constitución anonimiza al cerrar.
- MDA-5 antes de MDA-6: el escalamiento automático usa el manual.
- MDA-8 se difiere: listar no está en el camino a MDA-6. Su spec ya está escrito.
- MDA-2 se difiere (asignar): el SLA no depende de la asignación.
- MDA-7 se difiere: lee el cumplimiento de SLA que produce MDA-6.

## Preguntas abiertas

- Martín tiene que cargar MDA-8 y MDA-9 en Jira.
- Para MDA-4, Martín tiene que dar los plazos de SLA de cada prioridad.
