# CI/CD Pipeline — U1 `u1-skeleton`

Sources: team Way of Working, Testing Posture and Deployment practices, `reliability-design.md` and `security-design.md` (U1 NFR Design), `unit-of-work.md` (U1, U5), answers in `infrastructure-design-questions.md` (Q1 = A, Q2 = A).

## The pipeline in U1 (on the mob laptop)

1. `make setup` once: backend venv and `npm ci`.
2. Tests first for every behaviour; run `make test` while working.
3. Before the commit, `make verify`:
   1. `ruff check` on `backend/`
   2. `pytest` in `backend/`
   3. `vitest run` in `frontend/`
   4. `vite build` in `frontend/`
4. Only when `make verify` passes: one squash commit on `main` for U1, made locally.
5. A person pushes `main` when the team is ready. The AI never pushes.

| Stage | Gate | Fails when |
|---|---|---|
| Lint | `ruff check` | any ruff error |
| Backend tests | `pytest` | any failing test |
| Frontend tests | `vitest run` | any failing test |
| Build | `vite build` | build error |
| Commit | all four green | — |

`make verify` stops at the first failing step and returns a non-zero exit code.

## Deployment and rollback

No deploy in U1. U5 adds the GitHub Actions workflow (`make verify` and both image builds on every push) and the Docker Compose deploy run by a person. Rollback then is redeploying the previous `main`; U1's schema steps only add, so an older build still runs on a newer database.

## Secrets

None needed in U1. `DATABASE_URL` comes from the environment only; `.env` files are git-ignored; nothing secret is committed or printed by `make`.

## Rules the pipeline enforces

- Existing test assertions are never changed to make a test pass.
- No Docker in the development pipeline.
