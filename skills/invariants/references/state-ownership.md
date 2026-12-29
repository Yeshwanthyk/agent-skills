# State ownership

**Read when:** adding mutable state, caches, cleanup, concurrent writers, retries, restarts or external effects.

- Name the authoritative value and the one owner allowed to change it. Derive the rest. A stored copy needs a reason and an invalidation rule.
- Split write targets before adding a lock. Two workers writing their own field into one `state.json` still share a write target; `indexer-state.json` and `metrics-state.json` do not. Merge at the read boundary.
- When sharing is necessary, enforce it with a lock, transaction, compare-and-swap or exclusive owner. An instruction is not concurrency control.
- Ask what happens if this runs twice, or if the last run crashed halfway. Give repeatable operations a durable identity or a reconciliation step.
- A lost response does not prove the external action failed. Inspect authoritative state before retrying.
- Clean up only state you own or have proved abandoned. Age or a PID alone is not proof. Settle or cancel an old writer before replacing it.
- Before removing a gate that blocks progress, find out what it protects.
