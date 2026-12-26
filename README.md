# Agent Governance Gatekeeper — HACK-BLACKSITE

**Agent Stack 48 · Special Track: Human+Tech · Sub-area:
Collaboration & Trust**

A working prototype of a **governance agent for multi-agent
collaboration**: before any agent acts on a shared task, the
Gatekeeper verifies *who* the agent is, *what it is mandated to do*,
and *whether a human must approve* — and it records every decision,
allowed or blocked, in a tamper-evident decision log.

## The problem

Multi-agent systems fail on trust, not on capability. When several
agents share a task, nothing stops an unregistered agent from joining,
a helpful agent from exceeding its mandate, or a sensitive action
(publishing, spending, deleting, sharing externally) from going
through with no human ever seeing it. Collaboration without governance
is just shared risk.

## What the Gatekeeper does

1. **Identity and mandate registry** — every agent enters with an
   identity, a named human owner, an explicit closed mandate (the
   action types it may perform), a trust level, and an optional
   mandate expiry. No registry entry, no action.
2. **Trust policy checks** — each attempted action is checked against
   the mandate and a closed catalog of known action types. Sensitive
   actions additionally require a minimum trust level.
3. **Human approval gate** — sensitive actions never execute on the
   agent's say-so. They wait for the registered human owner to
   approve. Approvals are bound to the exact action, are
   **single-use**, and expire.
4. **Fail-closed by default** — unknown agent, unknown action,
   expired or revoked mandate, insufficient trust: blocked. Doubt
   always resolves to "no".
5. **Verifiable decision log** — an append-only, hash-chained log
   records executions, blocks, and approval requests. Altering any
   past entry breaks the chain and is detected on verification.

## Verified results

- 20 automated tests pass.
- The demo scenario walks a shared task through legitimate actions
  executed, out-of-mandate and unregistered actions blocked, a
  sensitive action held for human approval, a decision attempt by the
  wrong human rejected, the rightful owner's approval executing the
  action exactly once, a replay attempt blocked, and a revoked agent
  blocked. It finishes by verifying the decision-log chain.
- [Demo video](evidencia/demo-portero.mp4)

## Design principles

- **Governance is a gate, not a report.** The check happens *before*
  the action, on the only path the action can take.
- **Approvals authorize one exact action, once.** Not a role, not a
  session, not a similar action.
- **The log records refusals too.** A reviewer needs to see what was
  blocked and why, not only what succeeded.
- **Revocation is instant** and applies to pending work: an agent
  revoked after receiving an approval still cannot execute.

## Honest limits of this v1

- In the prototype, an approved action's effect is recorded in a
  controlled in-memory box; in a production integration the Gatekeeper
  would invoke the real tool or service at that single point.
- Policies are a closed catalog, not yet a declarative policy
  language.
- The decision log is a local hash chain; anchoring it to an external
  timestamping service is future work.

## License

MIT — see `LICENSE`.

---

Built by **HACK-BLACKSITE** for Agent Stack 48 (Human+Tech —
Collaboration & Trust). No keys or credentials are stored in this
project.
