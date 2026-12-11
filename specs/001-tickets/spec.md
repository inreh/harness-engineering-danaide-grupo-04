# MDA-1 — Crear y consultar tickets

Historia: [MDA-1](../../README.md#historias-cargadas-en-jira).

Este spec describe comportamiento. No elige stack, códigos de estado ni formato de error. Esos acuerdos están en [constitution.md](../../constitution.md).

## Contexto

Una persona de soporte registra un pedido de ayuda. Soporte y operaciones necesitan recuperar ese ticket por su identificador. Listar y filtrar tickets es la fase siguiente, [MDA-8](../002-listado/spec.md).

Un ticket guarda estos campos: identificador, cliente, nombre, contacto, categoría, prioridad, descripción, estado, nivel y asignación. En esta fase el estado es `abierto`, el nivel es `1` y no hay persona asignada.

La categoría es una de estas: `acceso y cuentas`, `consulta`, `incidente técnico`, `solicitud de cambio` u `otro`.

## Clarificaciones

### Sesión 2026-12-11

- P: Si un texto llega con espacios alrededor, ¿qué se guarda? → R: El texto recortado (R6).
- P: R10 (logs) repite la constitución, ¿se mantiene? → R: Se mantiene, para que la trazabilidad exija su test.
- P: ¿La categoría es texto libre? → R: No, es una lista cerrada de cinco valores, con `otro` (Contexto, R1, R9).
- P: Con 15 criterios, ¿se parte la fase? → R: Sí. Listar y filtrar pasa a [MDA-8](../002-listado/spec.md), una historia nueva.

## Historias

- Como persona de soporte, quiero crear un ticket con cliente, nombre, contacto, categoría, prioridad y descripción, para dejar registrado el pedido.
- Como persona de soporte u operaciones, quiero consultar un ticket por su identificador, para ver los datos con los que se creó.

## Criterios

- **R1.** When se solicita crear un ticket con cliente, nombre, contacto, categoría y descripción no vacíos después de recortar espacios, con una categoría de la lista del contexto y con prioridad `baja`, `media`, `alta` o `urgente`, the system shall persistir el ticket y devolverlo con todos sus campos.
- **R2.** When el sistema crea un ticket, the system shall asignarle un identificador opaco único, estado `abierto`, nivel `1` y sin persona asignada.
- **R3.** Where dos creaciones traen los mismos datos, the system shall persistir dos tickets distintos.
- **R4.** If falta cliente, nombre, contacto, categoría o descripción, o alguno de esos textos queda vacío después de recortar espacios, then the system shall rechazar la creación y no persistir el ticket.
- **R5.** If la prioridad no es `baja`, `media`, `alta` ni `urgente`, then the system shall rechazar la creación y no persistir el ticket.
- **R6.** The system shall guardar cliente, nombre, contacto y descripción como texto libre, recortado de espacios al principio y al final, sin validar el formato del contacto.
- **R7.** When se consulta un identificador que corresponde a un ticket, the system shall devolver ese ticket con todos sus campos.
- **R8.** If el identificador consultado no corresponde a ningún ticket, then the system shall indicar que no existe.
- **R9.** If la categoría no es una de la lista del contexto, then the system shall rechazar la creación y no persistir el ticket.
- **R10.** While el sistema escribe logs, the system shall omitir el nombre y el contacto de quien reporta.

## Fuera de alcance

- Listar y filtrar tickets ([MDA-8](../002-listado/spec.md)).
- Asignar y responder tickets (MDA-2).
- Cerrar tickets y anonimizar nombre y contacto (MDA-3).
- SLA por prioridad y SLA vencido (MDA-4, MDA-6).
- Escalar de nivel (MDA-5).
- Reportes para operaciones (MDA-7).
- Autenticación, edición de un ticket ya creado y validación del formato del contacto.

## Preguntas abiertas

Ninguna.
