"""Agente de gobernanza para colaboración multi-agente (HACK-BLACKSITE).

Capa de competencia para Agent Stack 48 — Special Track Human+Tech,
subárea Collaboration & Trust. Sin dependencias externas y sin red saliente:
solo biblioteca estándar de Python.
"""
from .registro import Agente, RegistroAgentes
from .politicas import MotorPoliticas, Decision, CATALOGO_ACCIONES
from .aprobaciones import PuertaAprobacion, Solicitud, huella_accion
from .bitacora import Bitacora, verificar_exportacion
from .nucleo import Portero, Resultado

__all__ = [
    "Agente",
    "RegistroAgentes",
    "MotorPoliticas",
    "Decision",
    "CATALOGO_ACCIONES",
    "PuertaAprobacion",
    "Solicitud",
    "huella_accion",
    "Bitacora",
    "verificar_exportacion",
    "Portero",
    "Resultado",
]
