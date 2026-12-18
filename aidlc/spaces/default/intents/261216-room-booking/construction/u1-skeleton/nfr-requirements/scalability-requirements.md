# Scalability Requirements — U1 `u1-skeleton`

Sources: `requirements.md`, `functional-spec.md` (U1), answers in `nfr-requirements-questions.md`.

| ID | Requirement | Target |
|---|---|---|
| SC1.1 | Rooms held | up to 500 rooms with no change in design (list returned whole, no paging) |
| SC1.2 | People using it at once | a handful in one office; one API process |
| SC1.3 | Growth path | none planned; adding paging later is an additive change to C1 |

Concurrency safety for bookings (NFR1) belongs to U2; U1 only creates the table it will guard.
