# Scalability Design — U1 `u1-skeleton`

Sources: `scalability-requirements.md` (U1 NFR Requirements), `contract-summary.md`, answers in `nfr-design-questions.md` (Q1 = A).

| Requirement | Design |
|---|---|
| SC1.1 up to 500 rooms | whole list in one response; index on `name_key` keeps the sort cheap |
| SC1.2 a handful of users | one uvicorn process; stateless API (all state in the database), so a second process would work without change |
| SC1.3 growth | paging could be added later as optional query parameters (additive change to C1) |

No horizontal scaling, load balancing or partitioning: one laptop deploy.
