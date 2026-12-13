"""Bitácora auditable de decisiones.

Registro append-only: cada entrada encadena el hash de la anterior, de modo
que cualquier alteración posterior de la historia se detecta al verificar
la cadena. Se registra todo: ejecuciones, bloqueos y solicitudes de
aprobación — también lo que NO se permitió, que es lo que un auditor
necesita ver.
"""
from __future__ import annotations

import hashlib
import json
import os


class Bitacora:
    def __init__(self, reloj) -> None:
        self._reloj = reloj
        self._entradas: list[dict] = []

    @staticmethod
    def _huella(entrada: dict) -> str:
        base = {
            k: entrada[k] for k in ("seq", "ts", "evento", "datos", "hash_prev")
        }
        return hashlib.sha256(
            json.dumps(base, sort_keys=True, ensure_ascii=False).encode("utf-8")
        ).hexdigest()

    def registrar(self, tipo_evento: str, datos: dict) -> dict:
        previa = self._entradas[-1]["hash"] if self._entradas else "GENESIS"
        entrada = {
            "seq": len(self._entradas) + 1,
            "ts": self._reloj(),
            "evento": tipo_evento,
            "datos": datos,
            "hash_prev": previa,
        }
        entrada["hash"] = self._huella(entrada)
        self._entradas.append(entrada)
        return entrada

    def verificar_cadena(self) -> bool:
        previa = "GENESIS"
        for entrada in self._entradas:
            if entrada["hash_prev"] != previa:
                return False
            if entrada["hash"] != self._huella(entrada):
                return False
            previa = entrada["hash"]
        return True

    @property
    def entradas(self) -> list[dict]:
        return list(self._entradas)

    def exportar(self, ruta: str) -> None:
        os.makedirs(os.path.dirname(ruta) or ".", exist_ok=True)
        with open(ruta, "w", encoding="utf-8") as f:
            for entrada in self._entradas:
                f.write(json.dumps(entrada, ensure_ascii=False) + "\n")

# NOCHE-2026-12-11: verificar una bitácora exportada sin confiar en memoria
def verificar_exportacion(ruta: str) -> dict:
    """Relee el JSONL exportado y recomputa la cadena. Devuelve conteo y
    primer seq roto (None si íntegra). No modifica el archivo."""
    previa="GENESIS"; total=0; roto=None
    with open(ruta,encoding="utf-8") as f:
        for linea in f:
            if not linea.strip(): continue
            total+=1
            try: e=json.loads(linea)
            except json.JSONDecodeError: roto=total; break
            if e.get("seq")!=total or e.get("hash_prev")!=previa or e.get("hash")!=Bitacora._huella(e):
                roto=e.get("seq",total); break
            previa=e["hash"]
    return {"entradas":total,"integra":roto is None,"primer_roto":roto}
