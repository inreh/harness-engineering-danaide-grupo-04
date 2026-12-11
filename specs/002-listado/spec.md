# MDA-8 — Listar y filtrar tickets

Historia: [MDA-8](../../README.md#historias-cargadas-en-jira). Sale de partir MDA-1 en el clarify del [spec 001](../001-tickets/spec.md).

Este spec describe comportamiento. No elige stack, códigos de estado ni formato de error. Esos acuerdos están en [constitution.md](../../constitution.md).

## Contexto

Soporte y operaciones necesitan encontrar tickets sin conocer su identificador. Los tickets, sus campos y sus valores válidos son los del [spec 001](../001-tickets/spec.md). En esta fase el único estado es `abierto`.

«Del más reciente al más antiguo» es el orden inverso al de creación: entre dos tickets creados en el mismo instante, va primero el que el sistema creó último.

## Clarificaciones

### Sesión 2026-12-11

Hechas sobre el spec 001, antes de partir la fase.

- P: ¿Cómo se ordenan dos tickets creados en el mismo instante? → R: Por orden de creación, el último primero (Contexto, R1, R2).
- P: ¿Qué pasa con un filtro de cliente vacío o con solo espacios? → R: Se ignora (R3, R4).

## Historias

- Como persona de soporte u operaciones, quiero listar tickets filtrando por estado, prioridad y cliente, para encontrar los que me importan.

## Criterios

- **R1.** When se listan tickets sin filtros, the system shall devolver todos, del más reciente al más antiguo, sin paginar.
- **R2.** When se listan tickets indicando estado, prioridad, cliente o cualquier combinación de esos filtros, the system shall devolver solo los que cumplen a la vez cada filtro presente, del más reciente al más antiguo, sin paginar.
- **R3.** When el filtro de cliente trae texto no vacío después de recortar espacios, the system shall quedarse con los tickets cuyo cliente es igual al texto indicado, con la misma distinción de mayúsculas.
- **R4.** If el filtro de cliente está presente pero queda vacío después de recortar espacios, then the system shall listar como si ese filtro no estuviera.
- **R5.** If el filtro de estado no es `abierto`, o el filtro de prioridad no es `baja`, `media`, `alta` ni `urgente`, then the system shall rechazar el listado.

## Fuera de alcance

- Crear y consultar tickets ([MDA-1](../001-tickets/spec.md)).
- Filtrar por categoría, nivel o asignación.
- Paginación.
- Reportes para operaciones (MDA-7).

## Preguntas abiertas

- MDA-8 todavía no está cargada en Jira: Martín tiene que crearla con este título.
