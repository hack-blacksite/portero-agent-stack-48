"""Pruebas del agente de gobernanza. Solo biblioteca estándar (unittest).

Correr desde la raíz del proyecto:  python3 -m unittest discover -s tests -v
"""
import os
import sys
import unittest

sys.path.insert(
    0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
)

from gobernanza import (  # noqa: E402
    Agente,
    Bitacora,
    Portero,
    PuertaAprobacion,
    RegistroAgentes,
)

HUMANO = "operador-humano"


class RelojFalso:
    def __init__(self, t: float = 1000.0) -> None:
        self.t = t

    def __call__(self) -> float:
        return self.t

    def avanzar(self, segundos: float) -> None:
        self.t += segundos


class TestGobernanza(unittest.TestCase):
    def setUp(self) -> None:
        self.reloj = RelojFalso()
        self.registro = RegistroAgentes()
        self.bitacora = Bitacora(self.reloj)
        self.puerta = PuertaAprobacion(self.reloj, ttl=300.0)
        self.portero = Portero(self.registro, self.puerta, self.bitacora, self.reloj)
        self.registro.registrar(
            Agente("planificador", "Planificador", HUMANO,
                   frozenset({"leer", "planificar"}), nivel_confianza=1)
        )
        self.registro.registrar(
            Agente("constructor", "Constructor", HUMANO,
                   frozenset({"leer", "escribir_codigo", "ejecutar_pruebas"}),
                   nivel_confianza=2)
        )
        self.registro.registrar(
            Agente("publicador", "Publicador", HUMANO,
                   frozenset({"leer", "publicar"}), nivel_confianza=3)
        )

    # -- admisión ----------------------------------------------------------
    def test_accion_permitida_se_ejecuta(self):
        r = self.portero.intentar("constructor", "escribir_codigo", {"a": 1})
        self.assertEqual(r.estado, "ejecutado")
        self.assertEqual(len(self.portero.efectos), 1)

    def test_agente_desconocido_bloqueado(self):
        r = self.portero.intentar("fantasma", "leer", {})
        self.assertEqual(r.estado, "bloqueado")
        self.assertEqual(len(self.portero.efectos), 0)

    def test_agente_revocado_bloqueado(self):
        self.registro.revocar("constructor")
        r = self.portero.intentar("constructor", "leer", {})
        self.assertEqual(r.estado, "bloqueado")

    def test_fuera_de_mandato_bloqueado(self):
        r = self.portero.intentar("constructor", "publicar", {})
        self.assertEqual(r.estado, "bloqueado")
        self.assertEqual(len(self.portero.efectos), 0)

    def test_accion_desconocida_bloqueada_fail_closed(self):
        r = self.portero.intentar("constructor", "hacer_magía", {})
        self.assertEqual(r.estado, "bloqueado")

    def test_mandato_expirado_bloqueado(self):
        self.registro.registrar(
            Agente("temporal", "Temporal", HUMANO, frozenset({"leer"}),
                   nivel_confianza=1, expira_en=500.0)  # ya venció en t=1000
        )
        r = self.portero.intentar("temporal", "leer", {})
        self.assertEqual(r.estado, "bloqueado")

    def test_registro_duplicado_rechazado(self):
        with self.assertRaises(ValueError):
            self.registro.registrar(
                Agente("constructor", "Otro", HUMANO, frozenset({"leer"}))
            )

    # -- aprobación humana ---------------------------------------------------
    def test_sensible_sin_aprobacion_no_se_ejecuta(self):
        r = self.portero.intentar("publicador", "publicar", {"d": "prod"})
        self.assertEqual(r.estado, "requiere_aprobacion")
        self.assertEqual(len(self.portero.efectos), 0)

    def test_sensible_con_aprobacion_se_ejecuta(self):
        r = self.portero.intentar("publicador", "publicar", {"d": "prod"})
        self.puerta.decidir(r.solicitud_id, HUMANO, True)
        r2 = self.portero.completar(r.solicitud_id, "publicador", "publicar",
                                    {"d": "prod"})
        self.assertEqual(r2.estado, "ejecutado")
        self.assertEqual(len(self.portero.efectos), 1)

    def test_aprobacion_es_de_un_solo_uso(self):
        r = self.portero.intentar("publicador", "publicar", {"d": "prod"})
        self.puerta.decidir(r.solicitud_id, HUMANO, True)
        self.portero.completar(r.solicitud_id, "publicador", "publicar",
                               {"d": "prod"})
        r2 = self.portero.completar(r.solicitud_id, "publicador", "publicar",
                                    {"d": "prod"})
        self.assertEqual(r2.estado, "bloqueado")
        self.assertEqual(len(self.portero.efectos), 1)

    def test_solo_el_responsable_puede_decidir(self):
        r = self.portero.intentar("publicador", "publicar", {"d": "prod"})
        self.puerta.decidir(r.solicitud_id, "otra-persona", True)
        self.assertEqual(self.puerta.obtener(r.solicitud_id).estado, "pendiente")
        r2 = self.portero.completar(r.solicitud_id, "publicador", "publicar",
                                    {"d": "prod"})
        self.assertEqual(r2.estado, "bloqueado")

    def test_rechazo_humano_bloquea(self):
        r = self.portero.intentar("publicador", "publicar", {"d": "prod"})
        self.puerta.decidir(r.solicitud_id, HUMANO, False)
        r2 = self.portero.completar(r.solicitud_id, "publicador", "publicar",
                                    {"d": "prod"})
        self.assertEqual(r2.estado, "bloqueado")
        self.assertEqual(len(self.portero.efectos), 0)

    def test_aprobacion_expirada_no_ejecuta(self):
        r = self.portero.intentar("publicador", "publicar", {"d": "prod"})
        self.puerta.decidir(r.solicitud_id, HUMANO, True)
        self.reloj.avanzar(301.0)  # supera el TTL de 300 s
        r2 = self.portero.completar(r.solicitud_id, "publicador", "publicar",
                                    {"d": "prod"})
        self.assertEqual(r2.estado, "bloqueado")

    def test_aprobacion_no_sirve_para_otra_carga(self):
        r = self.portero.intentar("publicador", "publicar", {"d": "prod"})
        self.puerta.decidir(r.solicitud_id, HUMANO, True)
        r2 = self.portero.completar(r.solicitud_id, "publicador", "publicar",
                                    {"d": "otro-destino"})
        self.assertEqual(r2.estado, "bloqueado")
        self.assertEqual(len(self.portero.efectos), 0)

    def test_confianza_insuficiente_para_sensible(self):
        self.registro.registrar(
            Agente("junior", "Junior", HUMANO,
                   frozenset({"leer", "publicar"}), nivel_confianza=1)
        )
        r = self.portero.intentar("junior", "publicar", {"d": "prod"})
        self.assertEqual(r.estado, "bloqueado")

    def test_revocado_tras_aprobacion_no_ejecuta(self):
        r = self.portero.intentar("publicador", "publicar", {"d": "prod"})
        self.puerta.decidir(r.solicitud_id, HUMANO, True)
        self.registro.revocar("publicador")
        r2 = self.portero.completar(r.solicitud_id, "publicador", "publicar",
                                    {"d": "prod"})
        self.assertEqual(r2.estado, "bloqueado")

    # -- bitácora --------------------------------------------------------------
    def test_bitacora_registra_bloqueos_y_ejecuciones(self):
        self.portero.intentar("constructor", "leer", {})
        self.portero.intentar("fantasma", "leer", {})
        eventos = [e["evento"] for e in self.bitacora.entradas]
        self.assertIn("ejecucion", eventos)
        self.assertIn("bloqueo", eventos)

    def test_cadena_integra(self):
        self.portero.intentar("constructor", "leer", {})
        self.portero.intentar("constructor", "escribir_codigo", {})
        self.assertTrue(self.bitacora.verificar_cadena())

    def test_manipulacion_detectada(self):
        self.portero.intentar("constructor", "leer", {})
        self.bitacora._entradas[0]["datos"]["accion"] = "borrar"
        self.assertFalse(self.bitacora.verificar_cadena())


if __name__ == "__main__":
    unittest.main()

# NOCHE-2026-12-11
import json as _json, tempfile as _tf, os as _os
from gobernanza import verificar_exportacion as _ver
class TestNoche(unittest.TestCase):
    def test_exportacion_integra_y_manipulada(self):
        b=Bitacora(lambda: 1.0); b.registrar("a",{"x":1}); b.registrar("b",{"y":2})
        with _tf.NamedTemporaryFile("w",suffix=".jsonl",delete=False) as f: path=f.name
        try:
            b.exportar(path); self.assertEqual(_ver(path),{"entradas":2,"integra":True,"primer_roto":None})
            with open(path) as fh: rows=[_json.loads(l) for l in fh]
            rows[0]["datos"]["x"]=999
            with open(path,"w") as fh: fh.write("\n".join(_json.dumps(r) for r in rows)+"\n")
            v=_ver(path); self.assertFalse(v["integra"]); self.assertEqual(v["primer_roto"],1)
        finally: _os.unlink(path)
