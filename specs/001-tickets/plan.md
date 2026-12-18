# Plan · MDA-1 — Crear y consultar tickets

Spec: [spec.md](spec.md) · Constitución: [constitution.md](../../constitution.md)

El spec dice qué hace el sistema; este plan dice cómo. Si una decisión de acá cambia lo que ve quien
usa la API, primero cambia el spec.

## Resumen

Una API HTTP con dos operaciones: crear un ticket y consultarlo por su identificador. Los tickets
se guardan en PostgreSQL. La API y la base levantan con Docker Compose, y los tests corren contra
esa base, como pide la constitución. El dominio en memoria que trajo la demo de la clase 4
(`app/tickets.py`) se reemplaza.

## Contexto técnico

| Tema | Decisión |
|---|---|
| Lenguaje | Python 3.12 |
| API | FastAPI, con modelos de Pydantic v2 para validar la entrada |
| Servidor | Uvicorn |
| Base | PostgreSQL 16 |
| Acceso a datos | SQLAlchemy 2 (core, sin ORM) con el driver psycopg 3 |
| Migraciones | Alembic, en `migrations/` (fuera de `app/`, para que no cuenten en la cobertura) |
| Tests | pytest, el `TestClient` de FastAPI y pytest-cov |
| Ejecución | Docker Compose: servicios `db`, `api` y `tests` |
| Configuración | Variables de entorno: `DATABASE_URL`, `POSTGRES_PASSWORD` |

Las versiones exactas se fijan en `requirements.txt` al implementar (la constitución lo deja para
ese momento). Quien revise el PR tiene que comprobar que cada versión fijada exista.

## Decisiones

**D1. Rutas.** `POST /tickets` crea y `GET /tickets/{id}` consulta. No hay `GET /tickets`: listar es
MDA-8.

**D2. Códigos de estado.**

| Caso | Criterio | Respuesta |
|---|---|---|
| Ticket creado | R1, R2, R3 | `201` con el ticket |
| Falta un campo, un texto queda vacío o un campo no es texto | R4 | `422` |
| Prioridad fuera de la lista | R5 | `422` |
| Categoría fuera de la lista | R9 | `422` |
| Ticket encontrado | R7 | `200` con el ticket |
| El id no corresponde a ningún ticket | R8 | `404` |

*Alternativa descartada:* `400` para la validación. Usamos `422` porque es lo que FastAPI devuelve
por defecto, y así no hace falta un manejador propio.

**D3. Formato de error.** El de FastAPI: `{"detail": ...}`. En los `422`, `detail` es la lista de
campos con problemas; en el `404`, `{"detail": "ticket no encontrado"}`. FastAPI repite en el `422`
el valor recibido (`input`). Eso va en la respuesta a quien lo mandó, no a un log, así que no rompe
R10.

**D4. Identificador opaco (R2).** Es un UUID v4 generado por la aplicación, como texto. En la ruta
se recibe como texto libre, no como `UUID`. Así, un id con un formato que no es UUID da `404` (R8)
y no `422`: quien consulta no necesita saber cómo es un id por dentro.
*Alternativa descartada:* un entero autoincremental. Deja adivinar cuántos tickets hay y los ids
de otros tickets.

**D5. Validación de la entrada (R1, R4, R5, R6, R9).** Un modelo de Pydantic con:

- cliente, nombre, contacto, categoría y descripción: texto estricto (un número o un `null` es
  `422`), recortado al principio y al final; si queda vacío, `422` (R4);
- prioridad: uno de `baja`, `media`, `alta`, `urgente`, tal cual, distinguiendo mayúsculas (R5);
- categoría: uno de `acceso y cuentas`, `consulta`, `incidente técnico`, `solicitud de cambio`,
  `otro`, tal cual, con tildes y distinguiendo mayúsculas (R9);
- contacto: sin validar el formato (R6);
- los campos que vengan de más (`id`, `estado`, `nivel`, `asignado`) se ignoran: los pone el
  sistema (R2).

Se valida antes de tocar la base, así que un pedido rechazado no deja nada guardado (R4, R5, R9).

**D6. Tabla `tickets`.**

| Columna | Tipo | Notas |
|---|---|---|
| `id` | `text` PK | UUID v4 (D4) |
| `secuencia` | `bigint` identity | Orden de creación. No se devuelve. MDA-8 la usa para desempatar |
| `cliente`, `nombre`, `contacto`, `descripcion` | `text not null` | Ya recortados (R6) |
| `categoria` | `text not null` + `CHECK` | Los cinco valores de R9 |
| `prioridad` | `text not null` + `CHECK` | Los cuatro valores de R5 |
| `estado` | `text not null` + `CHECK (estado = 'abierto')` | Las fases siguientes amplían el `CHECK` |
| `nivel` | `smallint not null` + `CHECK (nivel between 1 and 3)` | `1` al crear |
| `asignado` | `text null` | `null` al crear |
| `creado_en` | `timestamptz not null default now()` | No se devuelve. MDA-4 lo necesita para el SLA |

No hay restricción de unicidad sobre los datos: dos pedidos iguales son dos tickets (R3).
`secuencia` y `creado_en` se guardan desde ahora para no tener que migrar datos en MDA-8 y MDA-4.
No se devuelven porque el spec no los nombra entre los campos del ticket; la fase que los muestre
cambia primero su spec.

**D7. Respuesta (R1, R7).** Los diez campos del spec: `id`, `cliente`, `nombre`, `contacto`,
`categoria`, `prioridad`, `descripcion`, `estado`, `nivel` y `asignado`.

**D8. Logs sin nombre ni contacto (R10).** La aplicación loguea solo `id`, `categoria` y
`prioridad`, siempre campo por campo. Nunca se loguea el ticket entero, el cuerpo del pedido ni el
error de validación: el hook `datos_personales` no detecta esos casos. El log de acceso de Uvicorn
escribe la ruta (`/tickets/<id>`), no el cuerpo, así que no expone datos.
El test de R10 crea un ticket con un nombre y un contacto únicos, captura todos los logs de la
aplicación (`caplog` en el nivel más bajo, incluido un pedido rechazado) y comprueba que ninguno los
contiene. Ese test cubre también lo que el hook no ve. El `TestClient` no pasa por Uvicorn, así que
el log de acceso no entra en el test: queda cubierto por la configuración por defecto, que no
escribe cuerpos.

**D9. Docker Compose.**

- `db`: `postgres:16`. Usuario `mesa`, base `mesa`, contraseña desde `POSTGRES_PASSWORD`. Sin puerto
  publicado: solo la ven los otros servicios.
- `api`: corre `alembic upgrade head` y después Uvicorn en el puerto 8000. Espera a que `db` esté
  sana (`depends_on` con `healthcheck`).
- `tests`: la misma imagen; corre `pytest` con cobertura sobre la base de `db`.

La contraseña no va en el repo: cada máquina la pone en su `.env` (en `.env.example` sin valor) y el
CI genera una al azar en cada corrida. `DATABASE_URL` se arma en el compose a partir de ella.
`app/config.py` deja de tener una base SQLite por defecto: sin `DATABASE_URL`, la aplicación no
arranca.

**D10. Tests.**

- Contra PostgreSQL real, a través de la API, con el `TestClient`. Una sesión de pytest corre las
  migraciones una vez y cada test vacía la tabla antes de empezar.
- Un archivo por spec: `tests/test_001_tickets.py`, con un test `test_r<n>_...` por criterio, del R1
  al R10. Los tests de listado del archivo actual se borran: vuelven en `tests/test_002_listado.py`
  con MDA-8.
- Los criterios que dicen "no persistir" (R4, R5, R9) se comprueban consultando la tabla después
  del rechazo.
- Cobertura con `--cov=app --cov-fail-under=80`. `migrations/` y `tests/` quedan afuera, como pide
  la constitución.

**D11. Cambios al harness.**

- En `gates.yml`, `COMANDO_TESTS` pasa a ser `docker compose run --rm tests`, y el job exporta un
  `POSTGRES_PASSWORD` al azar.
- En `verificar_cierre.py`, `COMANDO_TESTS` usa el mismo compose. El archivo ya trae el ejemplo
  comentado.
- **Trazabilidad por spec.** Hoy el gate vincula un test por número de criterio en todo el repo: el
  `test_r1` de un spec "cubre" el R1 de otro. Se cambia para que cada spec `NNN` busque sus tests
  solo en `tests/test_NNN_*.py`. Va en un PR aparte de la rama `gates`, antes de cerrar MDA-1, porque
  cambia un control del equipo.

## Estructura

```
app/
  __init__.py
  config.py        # DATABASE_URL obligatoria
  main.py          # crea la app FastAPI y registra las rutas
  modelos.py       # Pydantic: TicketNuevo (entrada) y Ticket (salida)
  db.py            # engine, tabla tickets y conexión por pedido
  tickets.py       # crear y consultar (reemplaza la Mesa en memoria)
migrations/        # Alembic: la migración inicial crea la tabla tickets
tests/
  conftest.py      # migraciones, limpieza por test, cliente y captura de logs
  test_001_tickets.py
Dockerfile
docker-compose.yml
requirements.txt
```

## Trazabilidad

| Criterio | Dónde se resuelve | Test |
|---|---|---|
| R1 | D1, D2, D5, D7 | `test_r1_crea_y_devuelve_todos_los_campos` |
| R2 | D4, D6 | `test_r2_id_opaco_abierto_nivel_1_sin_asignar` |
| R3 | D6 (sin unicidad) | `test_r3_mismos_datos_dos_tickets` |
| R4 | D2, D5 | `test_r4_rechaza_campo_faltante_o_vacio` |
| R5 | D2, D5 | `test_r5_rechaza_prioridad_invalida` |
| R6 | D5, D6 | `test_r6_guarda_texto_recortado_sin_validar_contacto` |
| R7 | D1, D2, D7 | `test_r7_consulta_por_id` |
| R8 | D2, D4 | `test_r8_id_inexistente_o_malformado` |
| R9 | D2, D5 | `test_r9_rechaza_categoria_invalida` |
| R10 | D8 | `test_r10_logs_sin_nombre_ni_contacto` |

## Chequeo de la constitución

| Acuerdo | Cómo lo cumple el plan |
|---|---|
| Python, FastAPI, PostgreSQL, pytest, Docker Compose | Contexto técnico y D9 |
| Versiones elegidas al implementar | Se fijan en `requirements.txt`; el PR las verifica |
| El spec no elige stack, códigos ni formato de error | Todo eso está en este plan (D2, D3) |
| Tests de comportamiento contra PostgreSQL real con Compose | D10: los tests pasan por la API y usan la base de `db` |
| Cobertura de al menos 80%, sin tests ni migraciones | D10: `--cov=app --cov-fail-under=80`; migraciones fuera de `app/` |
| Sin autenticación | No hay ningún control de acceso en las rutas |
| Solo datos sintéticos | Los tests usan nombres y contactos inventados (`@ejemplo.test`) |
| Nombre y contacto fuera de los logs | D8 y su test, además del hook y el gate `datos_personales` |
| Anonimizar al cerrar (MDA-3) | No aplica en esta fase; la tabla no lo impide |
| Spec antes del código; una fase por vez | El spec está mergeado; este plan cubre solo MDA-1 |

## Riesgos y pendientes

- **Docker y Python 3.12 en las máquinas.** Sin Docker Desktop no corren los tests localmente; sin
  `python` en el PATH, los hooks de Cursor que fallan cerrado frenan todo. Cada integrante lo
  instala antes de implementar.
- **La trazabilidad todavía da un falso verde** hasta el cambio de D11.
- **No hay límite de largo para los textos.** El spec no lo pide. Si producto lo quiere, va primero
  al spec.

## Lo que sigue

1. Revisión de este plan por otra persona del grupo.
2. `tasks.md`: setup (Compose, migración, conftest), después un test que falla y su implementación
   por cada criterio, y al final los cambios de D11.
3. Implementación con TDD y cierre con `cerrar-fase`.
