"""El Portero: punto único de paso de toda acción en la tarea compartida.

Ningún agente actúa directamente: cada acción pasa por el Portero, que
1. verifica la identidad del agente y la vigencia de su mandato,
2. aplica el motor de políticas de confianza,
3. exige aprobación humana para las acciones sensibles,
4. ejecuta o bloquea (fail-closed), y
5. deja constancia de todo en la bitácora auditable.

En este prototipo el «efecto» de una acción aprobada se registra en una caja
controlada (`efectos`); en una integración real, ese es el punto donde el
Portero invocaría la herramienta o el servicio correspondiente.
"""
from __future__ import annotations

from .aprobaciones import huella_accion
from .politicas import MotorPoliticas


class Resultado:
    def __init__(self, estado: str, detalle: str, solicitud_id: str | None = None):
        # "ejecutado" | "bloqueado" | "requiere_aprobacion"
        self.estado = estado
        self.detalle = detalle
        self.solicitud_id = solicitud_id

    def __repr__(self) -> str:  # pragma: no cover - ayuda de depuración
        return f"Resultado({self.estado!r}, {self.detalle!r})"


class Portero:
    def __init__(self, registro, puerta, bitacora, reloj) -> None:
        self._registro = registro
        self._puerta = puerta
        self._bitacora = bitacora
        self._reloj = reloj
        self._politicas = MotorPoliticas()
        self.efectos: list[dict] = []

    # -- vía principal ----------------------------------------------------
    def intentar(self, agente_id: str, tipo_accion: str, carga: dict | None = None) -> Resultado:
        carga = carga or {}
        agente = self._registro.obtener(agente_id)
        decision = self._politicas.evaluar(agente, tipo_accion, self._reloj())

        if decision.veredicto == "bloquear":
            self._bitacora.registrar(
                "bloqueo",
                {
                    "agente": agente_id,
                    "accion": tipo_accion,
                    "motivos": decision.motivos,
                },
            )
            return Resultado("bloqueado", "; ".join(decision.motivos))

        if decision.veredicto == "aprobar":
            solicitud = self._puerta.crear(agente, tipo_accion, carga)
            self._bitacora.registrar(
                "aprobacion_solicitada",
                {
                    "agente": agente_id,
                    "accion": tipo_accion,
                    "solicitud": solicitud.id,
                    "responsable": agente.responsable,
                },
            )
            return Resultado(
                "requiere_aprobacion",
                "acción sensible: pendiente de aprobación humana",
                solicitud_id=solicitud.id,
            )

        return self._ejecutar(agente, tipo_accion, carga, via="directa")

    # -- vía con aprobación humana ----------------------------------------
    def completar(
        self,
        solicitud_id: str,
        agente_id: str,
        tipo_accion: str,
        carga: dict | None = None,
    ) -> Resultado:
        carga = carga or {}
        # Re-verificación en el momento de ejecutar: si el agente fue
        # revocado o su mandato venció después de la aprobación, no se ejecuta.
        agente = self._registro.obtener(agente_id)
        decision = self._politicas.evaluar(agente, tipo_accion, self._reloj())
        if decision.veredicto == "bloquear":
            self._bitacora.registrar(
                "bloqueo",
                {
                    "agente": agente_id,
                    "accion": tipo_accion,
                    "motivos": decision.motivos,
                    "solicitud": solicitud_id,
                },
            )
            return Resultado("bloqueado", "; ".join(decision.motivos))

        huella = huella_accion(agente_id, tipo_accion, carga)
        ok, motivo = self._puerta.consumir(solicitud_id, huella)
        if not ok:
            self._bitacora.registrar(
                "bloqueo",
                {
                    "agente": agente_id,
                    "accion": tipo_accion,
                    "motivos": [motivo],
                    "solicitud": solicitud_id,
                },
            )
            return Resultado("bloqueado", motivo)

        return self._ejecutar(agente, tipo_accion, carga, via=f"aprobación {solicitud_id}")

    # -- ejecución controlada ----------------------------------------------
    def _ejecutar(self, agente, tipo_accion: str, carga: dict, via: str) -> Resultado:
        efecto = {
            "agente": agente.agente_id,
            "accion": tipo_accion,
            "carga": carga,
            "via": via,
        }
        self.efectos.append(efecto)
        self._bitacora.registrar("ejecucion", efecto)
        return Resultado("ejecutado", f"{tipo_accion} ejecutada (vía {via})")
