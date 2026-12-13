# DISEÑO — Agente de Gobernanza para Colaboración Multi-Agente

_Producto de concurso de HACK-BLACKSITE para **Agent Stack 48** (LabLab/Starfield, 11–13 dic 2026). Capa de competencia: producto nuevo, construido para este evento. Cara pública: solo HACK-BLACKSITE._

## 1. Encaje con la subárea: Special Track Human+Tech → Collaboration & Trust

La subárea **Collaboration & Trust** trata de cómo humanos y agentes pueden colaborar con confianza verificable. Este producto ataca exactamente ese punto, con las cuatro preguntas que toda colaboración multi-agente debe responder antes de actuar:

| Pregunta de confianza | Respuesta del producto |
|---|---|
| ¿Quién eres? | Registro de identidad: ningún agente actúa sin estar registrado, con un humano responsable nombrado. |
| ¿Qué tienes permitido hacer? | Mandato cerrado por agente: solo los tipos de acción declarados; todo lo demás se bloquea. |
| ¿Quién responde por lo sensible? | Puerta de aprobación humana: publicar, gastar, borrar, compartir externo o cambiar permisos exige el sí del humano responsable, ligado a la huella exacta de la acción y de un solo uso. |
| ¿Cómo se demuestra después? | Bitácora auditable append-only con cadena de hashes: ejecuciones, bloqueos y solicitudes quedan registrados y cualquier alteración se detecta. |

El humano no es un espectador: es parte del circuito de decisión (Human+Tech), con poder real de aprobar, rechazar y revocar — y la revocación surte efecto al instante, incluso sobre aprobaciones ya concedidas y aún no ejecutadas.

## 2. Premios de patrocinadores del evento (investigación 2026-12-09)

Según la investigación de las páginas oficiales del evento, Agent Stack 48 publica **tres premios de patrocinadores**, además de su bolsa principal (aún no publicada en la página al momento de la investigación; se anuncia antes del kickoff):

- **Wellknown:** $588 por miembro.
- **Sandcovery:** $500 en créditos.
- **Human+Tech Week:** $399.

Este producto se presenta a la subárea **Collaboration & Trust** del Special Track Human+Tech, que es su encaje natural: gobernanza de la colaboración entre agentes y humanos. La estrategia de entrega es optar a la subárea y mantener elegibilidad a los premios de patrocinadores compatibles, sin prometer ninguno: el jurado decide.

## 3. Arquitectura (5 piezas, Python puro, sin red saliente)

1. **`registro.py` — Identidad y mandato.** Agente = identidad + humano responsable + mandato (conjunto cerrado de acciones) + nivel de confianza (1–3) + expiración opcional + revocación.
2. **`politicas.py` — Motor de políticas.** Catálogo cerrado de 9 tipos de acción (4 ordinarias, 5 sensibles). Veredictos: permitir / aprobar (exige humano) / bloquear. **Fail-closed**: agente desconocido, acción desconocida, mandato expirado o revocado, o confianza insuficiente → bloqueo.
3. **`aprobaciones.py` — Puerta humana.** Solicitudes con huella SHA-256 de (agente, acción, carga); decide solo el humano responsable; TTL de 300 s; consumo de un solo uso; la huella debe coincidir al ejecutar.
4. **`bitacora.py` — Bitácora auditable.** Append-only, cada entrada encadena el hash de la anterior (génesis «GENESIS»); `verificar_cadena()` detecta cualquier manipulación.
5. **`nucleo.py` — El Portero.** Punto único de paso: `intentar()` para la vía directa/con aprobación pendiente y `completar()` para ejecutar tras la decisión humana, con re-verificación del agente en el momento de ejecutar. El efecto de una acción aprobada se registra en una caja controlada (en producción, ese punto invocaría la herramienta real).

## 4. Decisiones de diseño

- **La aprobación autoriza una acción exacta, una vez** — no un rol ni una sesión. Cambiar un solo campo de la carga invalida la huella (probado).
- **Se registra también lo bloqueado.** La confianza se demuestra mostrando los rechazos y sus motivos, no solo los éxitos.
- **Sin dependencias ni red.** Biblioteca estándar solamente: el prototipo corre en cualquier máquina con Python 3, se audita entero en minutos y no llama a ningún servicio externo.
- **Determinismo en pruebas.** El reloj es inyectable: las pruebas controlan el tiempo (expiraciones y TTL) sin esperas reales.

## 5. Verificación (2026-12-09)

- **20/20 pruebas** (re-verificado 2026-12-11 noche; 19/19 el 2026-12-09) automatizadas en verde (unittest): admisión, mandato, fail-closed, aprobación humana (un solo uso, solo el responsable, expiración, huella), revocación posterior a la aprobación, e integridad/manipulación de la bitácora.
- **Demo** corrida con salida 0: 10 pasos narrados, 3 efectos ejecutados, 5 bloqueos, 9 eventos en bitácora, cadena íntegra verificada y bitácora exportada a `evidencia/bitacora-demo.jsonl`.
- Evidencia completa en `evidencia/verificacion-2026-12-09.txt`.

## 6. Límites honestos de la v1

- El «efecto» de ejecutar es una caja controlada en memoria; la integración con herramientas reales es el paso siguiente.
- Las políticas viven en código (catálogo cerrado), no en un lenguaje declarativo de políticas.
- La bitácora es local; anclarla a un servicio externo de sellado de tiempo queda fuera de esta versión.
