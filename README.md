# Agent Governance Gatekeeper — HACK-BLACKSITE

**Agent Stack 48 · Special Track: Human+Tech · Sub-area: Collaboration & Trust**

A working prototype of a **governance agent for multi-agent collaboration**:
before any agent acts on a shared task, the Gatekeeper verifies *who* the
agent is, *what it is mandated to do*, and *whether a human must approve* —
and it writes every decision, allowed or blocked, into a tamper-evident
audit log.

## The problem

Multi-agent systems fail on trust, not on capability. When several agents
share a task, nothing stops an unregistered agent from joining, a helpful
agent from exceeding its mandate, or a sensitive action (publishing,
spending, deleting, sharing externally) from going through with no human
ever seeing it. Collaboration without governance is just shared risk.

## What the Gatekeeper does

1. **Identity & mandate registry** — every agent enters with an identity, a
   named human owner, an explicit closed mandate (the action types it may
   perform), a trust level, and an optional mandate expiry. No registry
   entry, no action.
2. **Trust policy engine** — each attempted action is checked against the
   mandate and a closed catalog of known action types. Sensitive actions
   additionally require a minimum trust level.
3. **Human approval gate** — sensitive actions never execute on the agent's
   say-so. They wait for the registered human owner to approve. Approvals
   are bound to the exact fingerprint of the action (agent + type +
   payload), are **single-use**, and expire.
4. **Fail-closed by default** — unknown agent, unknown action, expired or
   revoked mandate, insufficient trust: blocked. Doubt always resolves to
   "no".
5. **Auditable log** — an append-only, hash-chained decision log records
   executions, blocks, and approval requests. Altering any past entry
   breaks the chain and is detected on verification.

## Quickstart

Pure Python 3 standard library. No dependencies, no network access.

```bash
# Run the test suite (20 tests)
python3 -m unittest discover -s tests -v

# Run the demo scenario
python3 src/demo.py
```

The demo walks a shared task through ten beats: two legitimate actions
executed, an out-of-mandate action blocked, an unregistered agent blocked,
an unknown action blocked, a sensitive action held for human approval, a
decision attempt by the *wrong* human rejected, the rightful owner's
approval executing the action exactly once, a replay attempt blocked, and
a revoked agent blocked. It finishes by verifying the audit chain and
exporting the log to `evidencia/bitacora-demo.jsonl`.

## Layout

```
src/gobernanza/registro.py     identity & mandate registry
src/gobernanza/politicas.py    trust policy engine (fail-closed)
src/gobernanza/aprobaciones.py human approval gate (single-use, fingerprinted)
src/gobernanza/bitacora.py     hash-chained auditable log
src/gobernanza/nucleo.py       the Gatekeeper: single entry point for actions
src/demo.py                    runnable demo scenario
tests/test_gobernanza.py       20 automated tests
docs/DISENO.md                 design notes and event fit (Spanish)
PLAN.md                        remaining steps to submit
evidencia/                     captured test + demo output
```

## Design principles

- **Governance is a gate, not a report.** The check happens *before* the
  action, on the only path the action can take.
- **Approvals authorize one exact action, once.** Not a role, not a
  session, not a similar action.
- **The log records refusals too.** An auditor needs to see what was
  blocked and why, not only what succeeded.
- **Revocation is instant and retroactive to pending work.** An agent
  revoked after receiving an approval still cannot execute.

## Honest limits of this v1

- In the prototype, an approved action's "effect" is recorded in a
  controlled in-memory box; in a production integration the Gatekeeper
  would invoke the real tool or service at that single point.
- Policies are a closed catalog in code, not yet a declarative policy
  language.
- The audit log is a local hash chain; anchoring it to an external
  timestamping service is future work.

## License

MIT — see `LICENSE`.

---

Built by **HACK-BLACKSITE** for Agent Stack 48 (Human+Tech —
Collaboration & Trust).

## Submission status (12 Dec 2026)

Code, tests and design notes are in this folder. Still pending before submitting: create the team on the event platform, record the demo video, capture fresh test/demo evidence into `evidencia/`, publish this project in a public repository for the judges, and complete the submission form. See `docs/ENTREGA.md` for the checklist. No keys or credentials are stored in this project.

## Equipo

HACK-BLACKSITE — José Castillo. Evento: LabLab Agent Stack.

## Vídeo demo

[Vídeo demo del Portero](evidencia/demo-portero.mp4)
