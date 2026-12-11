"""Dominio de MDA-1 (crear y consultar tickets), sin HTTP ni base de datos.

Es lo justo para la demo de los gates de la clase 4: la API, el compose y la base quedan para el plan
de cada grupo.
"""
import logging
import uuid

PRIORIDADES = ("baja", "media", "alta", "urgente")
ESTADOS = ("abierto",)
CAMPOS_TEXTO = ("cliente", "nombre", "contacto", "categoria", "descripcion")

log = logging.getLogger("mesa")


class TicketInvalido(ValueError):
    """Los datos no alcanzan para crear el ticket o el filtro no es válido."""


class Mesa:
    def __init__(self):
        self._tickets = []

    def crear(self, datos):
        for campo in CAMPOS_TEXTO:
            valor = datos.get(campo)
            if not isinstance(valor, str) or not valor.strip():
                raise TicketInvalido(f"falta {campo}")
        if datos.get("prioridad") not in PRIORIDADES:
            raise TicketInvalido("prioridad inválida")
        ticket = {campo: datos[campo] for campo in CAMPOS_TEXTO}
        ticket.update(id=uuid.uuid4().hex, prioridad=datos["prioridad"], estado="abierto", nivel=1,
                      asignado=None)
        self._tickets.append(ticket)
        log.info("ticket creado id=%s cliente=%s prioridad=%s", ticket["id"], ticket["cliente"],
                 ticket["prioridad"])
        return dict(ticket)

    def consultar(self, identificador):
        for ticket in self._tickets:
            if ticket["id"] == identificador:
                return dict(ticket)
        return None

    def listar(self, estado=None, prioridad=None, cliente=None):
        if estado is not None and estado not in ESTADOS:
            raise TicketInvalido("estado inválido")
        if prioridad is not None and prioridad not in PRIORIDADES:
            raise TicketInvalido("prioridad inválida")
        elegidos = [
            t for t in self._tickets
            if (estado is None or t["estado"] == estado)
            and (prioridad is None or t["prioridad"] == prioridad)
            and (cliente is None or t["cliente"] == cliente)
        ]
        return [dict(t) for t in reversed(elegidos)]
