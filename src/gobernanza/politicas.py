"""Motor de políticas de confianza.

Decide, para cada acción intentada, uno de tres veredictos:
- "permitir": la acción está dentro del mandato y no es sensible.
- "aprobar": la acción es sensible y exige aprobación humana previa.
- "bloquear": la acción no procede.

Fail-closed: cualquier duda (agente desconocido, acción desconocida,
mandato expirado, confianza insuficiente) bloquea.
"""

# Catálogo cerrado de acciones conocidas. Todo lo que no esté aquí se bloquea.
CATALOGO_ACCIONES = {
    "leer": {"sensible": False},
    "planificar": {"sensible": False},
    "escribir_codigo": {"sensible": False},
    "ejecutar_pruebas": {"sensible": False},
    "publicar": {"sensible": True},
    "gastar": {"sensible": True},
    "borrar": {"sensible": True},
    "compartir_externo": {"sensible": True},
    "modificar_permisos": {"sensible": True},
}

# Nivel mínimo de confianza para que una acción sensible pueda siquiera
# llegar a la puerta de aprobación humana.
NIVEL_MINIMO_SENSIBLE = 2


class Decision:
    def __init__(self, veredicto: str, motivos: list[str]) -> None:
        self.veredicto = veredicto  # "permitir" | "aprobar" | "bloquear"
        self.motivos = motivos

    def __repr__(self) -> str:  # pragma: no cover - ayuda de depuración
        return f"Decision({self.veredicto!r}, {self.motivos!r})"


class MotorPoliticas:
    def evaluar(self, agente, tipo_accion: str, ahora: float) -> Decision:
        if agente is None:
            return Decision("bloquear", ["agente no registrado"])
        if agente.revocado:
            return Decision("bloquear", ["agente revocado"])
        if agente.expira_en is not None and ahora > agente.expira_en:
            return Decision("bloquear", ["mandato expirado"])
        if tipo_accion not in CATALOGO_ACCIONES:
            return Decision("bloquear", [f"acción desconocida: {tipo_accion}"])
        if tipo_accion not in agente.mandato:
            return Decision("bloquear", [f"fuera de mandato: {tipo_accion}"])
        if CATALOGO_ACCIONES[tipo_accion]["sensible"]:
            if agente.nivel_confianza < NIVEL_MINIMO_SENSIBLE:
                return Decision(
                    "bloquear",
                    ["nivel de confianza insuficiente para acción sensible"],
                )
            return Decision(
                "aprobar", ["acción sensible: requiere aprobación humana"]
            )
        return Decision("permitir", ["dentro de mandato, acción no sensible"])
