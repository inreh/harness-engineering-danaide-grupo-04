"""Un test por criterio de specs/001-tickets/spec.md, con el id en el nombre."""
import pytest

from app.tickets import Mesa, TicketInvalido

DATOS = {"cliente": "ACME", "nombre": "Ana Sintética", "contacto": "ana@ejemplo.test",
         "categoria": "acceso", "prioridad": "alta", "descripcion": "No puedo entrar"}


@pytest.fixture
def mesa():
    return Mesa()


def test_r1_crea_y_devuelve_todos_los_campos(mesa):
    ticket = mesa.crear(DATOS)
    assert {k: ticket[k] for k in DATOS} == DATOS


def test_r2_identificador_estado_nivel_y_sin_asignar(mesa):
    ticket = mesa.crear(DATOS)
    assert ticket["id"] and ticket["estado"] == "abierto" and ticket["nivel"] == 1
    assert ticket["asignado"] is None


def test_r3_mismos_datos_dos_tickets(mesa):
    assert mesa.crear(DATOS)["id"] != mesa.crear(DATOS)["id"]
    assert len(mesa.listar()) == 2


@pytest.mark.parametrize("campo", ["cliente", "nombre", "contacto", "categoria", "descripcion"])
def test_r4_rechaza_campo_vacio(mesa, campo):
    with pytest.raises(TicketInvalido):
        mesa.crear({**DATOS, campo: "   "})
    assert mesa.listar() == []


def test_r5_rechaza_prioridad_invalida(mesa):
    with pytest.raises(TicketInvalido):
        mesa.crear({**DATOS, "prioridad": "crítica"})
    assert mesa.listar() == []


def test_r6_contacto_sin_validar_formato(mesa):
    assert mesa.crear({**DATOS, "contacto": "interno 1234"})["contacto"] == "interno 1234"


def test_r7_consulta_por_identificador(mesa):
    ticket = mesa.crear(DATOS)
    assert mesa.consultar(ticket["id"]) == ticket


def test_r8_identificador_inexistente(mesa):
    assert mesa.consultar("no-existe") is None


def test_r9_lista_del_mas_reciente_al_mas_antiguo(mesa):
    primero, segundo = mesa.crear(DATOS), mesa.crear(DATOS)
    assert [t["id"] for t in mesa.listar()] == [segundo["id"], primero["id"]]


def test_r10_filtros_combinados(mesa):
    mesa.crear(DATOS)
    urgente = mesa.crear({**DATOS, "prioridad": "urgente"})
    assert mesa.listar(estado="abierto", prioridad="urgente") == [urgente]


def test_r11_cliente_exacto_con_mayusculas(mesa):
    mesa.crear(DATOS)
    assert mesa.listar(cliente="acme") == []
    assert len(mesa.listar(cliente="ACME")) == 1


def test_r12_rechaza_filtros_invalidos(mesa):
    with pytest.raises(TicketInvalido):
        mesa.listar(estado="cerrado")
    with pytest.raises(TicketInvalido):
        mesa.listar(prioridad="crítica")
