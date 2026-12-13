"""Registro de identidad y mandato de agentes.

Cada agente que entra a una tarea compartida debe estar registrado con:
- una identidad propia,
- un humano responsable identificable,
- un mandato explícito (los tipos de acción que puede realizar),
- un nivel de confianza,
- y, opcionalmente, una fecha de expiración de su mandato.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Agente:
    agente_id: str
    nombre: str
    responsable: str  # humano responsable del agente
    mandato: frozenset  # tipos de acción autorizados
    nivel_confianza: int = 1  # 1 = bajo, 2 = medio, 3 = alto
    expira_en: float | None = None  # instante tras el cual el mandato vence
    revocado: bool = False


class RegistroAgentes:
    """Libro de agentes admitidos en la tarea compartida."""

    def __init__(self) -> None:
        self._agentes: dict[str, Agente] = {}

    def registrar(self, agente: Agente) -> Agente:
        if agente.agente_id in self._agentes:
            raise ValueError(f"agente duplicado: {agente.agente_id}")
        self._agentes[agente.agente_id] = agente
        return agente

    def obtener(self, agente_id: str) -> Agente | None:
        return self._agentes.get(agente_id)

    def revocar(self, agente_id: str) -> Agente | None:
        agente = self._agentes.get(agente_id)
        if agente is not None:
            agente.revocado = True
        return agente

    def listar(self) -> list[Agente]:
        return list(self._agentes.values())
