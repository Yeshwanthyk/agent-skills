# Boundary discipline

**Read when:** changing data contracts, domain types, external input, validation or error handling.

- Parse untrusted values into domain types at the boundary. Persisted rows and messages between processes count as untrusted.
- Derive types from the authoritative schema (protobuf, OpenAPI, migrations, token files).
- A cast, repeated null check or "should never happen" throw marks a type that is too weak. Move the check into the type, then stop.
- Use one status for mutually exclusive modes, and a discriminated union when modes carry different data. Give each state its own case rather than `isX ? a : b`. A second boolean kept in sync with the first means a missing state.
- Handle variants exhaustively, so a new one fails at every site that must handle it.
- A client gate checks what the server enforces for that exact action. Gating a create button on the route's update permission lets through users the endpoint will reject.
- Add an adapter or extracted layer only when it hides something; a layering rule alone is no reason.
