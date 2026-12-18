# Discovered Rules

> Hard constraints the person selected in the practices interview (Q7, answers
> A, B, C and D), taken from `docs/technical-environment.md` § Rules and
> § Prohibited.

## Mandated

- ALWAYS have the database itself enforce that bookings never overlap, on SQLite and on PostgreSQL, not only a check in Python before inserting.
- ALWAYS return errors from every endpoint as JSON `{"detail": "<message>"}`.
- ALWAYS use `httpx` as the only HTTP client.
- ALWAYS use plain SQL with a database constraint for the booking rule.
- ALWAYS write styles as plain CSS in `frontend/src/styles.css`.
- ALWAYS write the frontend in plain JavaScript.

## Forbidden

- NEVER use `requests`.
- NEVER use an ORM for the booking rule.
- NEVER use a CSS framework or UI kit.
- NEVER use TypeScript.
- NEVER use Docker for local development; Docker is only for the deploy on the mob laptop.
- NEVER change an existing test assertion to make a test pass.
