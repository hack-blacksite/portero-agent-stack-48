"""Puerta de aprobación humana.

Las acciones sensibles no se ejecutan por decisión del agente: quedan
pendientes hasta que el humano responsable del agente las aprueba.

Propiedades:
- La aprobación se liga a la huella exacta de la acción (agente + tipo +
  carga). Cambiar cualquier detalle invalida la aprobación.
- Es de un solo uso: consumida una vez, no sirve para repetir la acción.
- Solo puede decidir el humano responsable registrado para ese agente.
- Expira: una aprobación vieja no autoriza nada.
"""
from __future__ import annotations

import hashlib
import json

TTL_DEFECTO = 300.0  # segundos de vigencia de una solicitud


def huella_accion(agente_id: str, tipo_accion: str, carga: dict) -> str:
    base = {"agente": agente_id, "accion": tipo_accion, "carga": carga}
    return hashlib.sha256(
        json.dumps(base, sort_keys=True, ensure_ascii=False).encode("utf-8")
    ).hexdigest()


class Solicitud:
    def __init__(
        self,
        solicitud_id: str,
        huella: str,
        agente_id: str,
        responsable: str,
        creada_en: float,
        expira_en: float,
    ) -> None:
        self.id = solicitud_id
        self.huella = huella
        self.agente_id = agente_id
        self.responsable = responsable
        self.creada_en = creada_en
        self.expira_en = expira_en
        # pendiente | aprobada | rechazada | consumida | expirada
        self.estado = "pendiente"


class PuertaAprobacion:
    def __init__(self, reloj, ttl: float = TTL_DEFECTO) -> None:
        self._reloj = reloj
        self._ttl = ttl
        self._solicitudes: dict[str, Solicitud] = {}
        self._contador = 0

    def crear(self, agente, tipo_accion: str, carga: dict) -> Solicitud:
        self._contador += 1
        ahora = self._reloj()
        solicitud = Solicitud(
            solicitud_id=f"APR-{self._contador:04d}",
            huella=huella_accion(agente.agente_id, tipo_accion, carga),
            agente_id=agente.agente_id,
            responsable=agente.responsable,
            creada_en=ahora,
            expira_en=ahora + self._ttl,
        )
        self._solicitudes[solicitud.id] = solicitud
        return solicitud

    def obtener(self, solicitud_id: str) -> Solicitud | None:
        return self._solicitudes.get(solicitud_id)

    def decidir(self, solicitud_id: str, humano: str, aprueba: bool):
        """Registra la decisión del humano. Devuelve (solicitud, motivo)."""
        solicitud = self._solicitudes.get(solicitud_id)
        if solicitud is None:
            return None, "solicitud inexistente"
        if solicitud.estado != "pendiente":
            return solicitud, f"la solicitud ya está {solicitud.estado}"
        if humano != solicitud.responsable:
            return solicitud, "solo el humano responsable puede decidir"
        if self._reloj() > solicitud.expira_en:
            solicitud.estado = "expirada"
            return solicitud, "solicitud expirada"
        solicitud.estado = "aprobada" if aprueba else "rechazada"
        return solicitud, "ok"

    def consumir(self, solicitud_id: str, huella: str):
        """Consume una aprobación aprobada para ejecutar su acción exacta.

        Devuelve (ok, motivo). Tras un consumo correcto la aprobación queda
        quemada: no puede reutilizarse.
        """
        solicitud = self._solicitudes.get(solicitud_id)
        if solicitud is None:
            return False, "solicitud inexistente"
        if solicitud.estado != "aprobada":
            return False, f"solicitud no aprobada (estado: {solicitud.estado})"
        if self._reloj() > solicitud.expira_en:
            solicitud.estado = "expirada"
            return False, "solicitud expirada"
        if solicitud.huella != huella:
            return False, "la huella no coincide con la acción aprobada"
        solicitud.estado = "consumida"
        return True, "ok"
