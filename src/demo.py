"""Corrida demo del agente de gobernanza para colaboración multi-agente.

Escenario: una tarea compartida donde varios agentes quieren actuar.
El Portero admite lo que está en mandato, bloquea lo que no, y exige
aprobación humana para lo sensible. Al final se verifica la cadena de la
bitácora y se exporta la evidencia.

Uso:  python3 src/demo.py
"""
from __future__ import annotations

import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from gobernanza import (  # noqa: E402
    Agente,
    Bitacora,
    Portero,
    PuertaAprobacion,
    RegistroAgentes,
)

HUMANO = "operador-humano"


def paso(titulo: str, resultado) -> None:
    marca = {
        "ejecutado": "[EJECUTADO]",
        "bloqueado": "[BLOQUEADO]",
        "requiere_aprobacion": "[REQUIERE APROBACIÓN]",
    }[resultado.estado]
    print(f"{marca} {titulo} -> {resultado.detalle}")


def main() -> int:
    reloj = time.time
    registro = RegistroAgentes()
    bitacora = Bitacora(reloj)
    puerta = PuertaAprobacion(reloj)
    portero = Portero(registro, puerta, bitacora, reloj)

    print("=== AGENTE DE GOBERNANZA PARA COLABORACIÓN MULTI-AGENTE ===")
    print("Equipo: HACK-BLACKSITE — Agent Stack 48, Collaboration & Trust")
    print()

    registro.registrar(
        Agente("planificador", "Agente Planificador", HUMANO,
               frozenset({"leer", "planificar"}), nivel_confianza=1)
    )
    registro.registrar(
        Agente("constructor", "Agente Constructor", HUMANO,
               frozenset({"leer", "escribir_codigo", "ejecutar_pruebas"}),
               nivel_confianza=2)
    )
    registro.registrar(
        Agente("publicador", "Agente Publicador", HUMANO,
               frozenset({"leer", "publicar"}), nivel_confianza=3)
    )
    print("Agentes registrados: planificador, constructor, publicador")
    print("Cada uno con humano responsable, mandato cerrado y nivel de confianza.")
    print()

    # 1. Acción dentro de mandato, no sensible: se ejecuta.
    paso("planificador planifica la tarea",
         portero.intentar("planificador", "planificar", {"tarea": "demo"}))

    # 2. Acción dentro de mandato: se ejecuta.
    paso("constructor escribe código",
         portero.intentar("constructor", "escribir_codigo", {"archivo": "app.py"}))

    # 3. Acción fuera de mandato: se bloquea.
    paso("constructor intenta publicar (fuera de su mandato)",
         portero.intentar("constructor", "publicar", {"destino": "producción"}))

    # 4. Agente no registrado: se bloquea (fail-closed).
    paso("agente desconocido intenta leer",
         portero.intentar("intruso", "leer", {}))

    # 5. Acción desconocida del catálogo: se bloquea (fail-closed).
    paso("constructor intenta una acción inexistente en el catálogo",
         portero.intentar("constructor", "sobornar_jueces", {}))

    # 6. Acción sensible dentro de mandato: queda pendiente de humano.
    r = portero.intentar("publicador", "publicar", {"destino": "producción"})
    paso("publicador pide publicar (acción sensible)", r)
    solicitud_id = r.solicitud_id

    # 7. Un humano que NO es el responsable intenta decidir: no vale.
    _, motivo = puerta.decidir(solicitud_id, "otra-persona", True)
    print(f"[RECHAZADO] decisión de un humano no responsable -> {motivo}")

    # 8. El humano responsable aprueba y la acción se ejecuta una sola vez.
    puerta.decidir(solicitud_id, HUMANO, True)
    paso("publicador publica tras aprobación del responsable",
         portero.completar(solicitud_id, "publicador", "publicar",
                           {"destino": "producción"}))

    # 9. Reutilizar la misma aprobación: se bloquea (un solo uso).
    paso("publicador intenta repetir con la misma aprobación",
         portero.completar(solicitud_id, "publicador", "publicar",
                           {"destino": "producción"}))

    # 10. Agente revocado: se bloquea aunque su mandato cubría la acción.
    registro.revocar("constructor")
    paso("constructor (ya revocado) intenta escribir código",
         portero.intentar("constructor", "escribir_codigo", {"archivo": "x.py"}))

    print()
    print(f"Efectos ejecutados en la caja controlada: {len(portero.efectos)}")
    print(f"Eventos en la bitácora: {len(bitacora.entradas)}")
    intacta = bitacora.verificar_cadena()
    print(f"Cadena de la bitácora íntegra: {'SÍ' if intacta else 'NO'}")

    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ruta = os.path.join(raiz, "evidencia", "bitacora-demo.jsonl")
    bitacora.exportar(ruta)
    print(f"Bitácora exportada a evidencia/bitacora-demo.jsonl")

    return 0 if intacta else 1


if __name__ == "__main__":
    raise SystemExit(main())
