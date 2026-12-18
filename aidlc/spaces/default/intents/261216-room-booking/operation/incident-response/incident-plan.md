# Incident Plan — Room Booker

## Targets

| Target | Value | How it is met |
|---|---|---|
| **RTO** | 1 office hour | runbooks R1–R7; rollback to `deployed` takes minutes; a restore takes under 15 min at this data size |
| **RPO** | 1 office day | a backup at every deploy, plus one **each office morning** taken by the driver (`docs/deploy.md`) |

## Flow

1. **Detect.** Alarm A1–A5 (`operation/observability-setup/alarms.md`), a user reporting in `#room-booker-users` (PLACEHOLDER), or the badge showing "API not reachable".
2. **Declare.** The driver sets the severity (`escalation-matrix.md`) and posts it in `#room-booker-team` (PLACEHOLDER): **Status** (investigating / identified / mitigating / resolved), **Impact**, **Next step**, **Next update at**.
3. **Mitigate first.** Follow the matching runbook in `runbooks.md`. If the incident started with a deploy, roll back to `deployed` at once (`operation/deployment-pipeline/rollback-runbook.md`) and look for the cause afterwards.
4. **Update** every 30 min for a SEV1 and every hour for a SEV2, in both channels when users are affected.
5. **Resolve.** The poller says "health is OK again", `smoke_check.py` passes, and "API connected" shows. Post "resolved" in both channels.
6. **Review.** For a SEV1 or SEV2, the mob writes a blameless post-incident review within 2 office days.

## Post-incident review template

Keep these in the team's notes. If kept in the repository, write roles, not names.

- **Timeline:** detection, declaration, each action, resolution (laptop time).
- **Impact:** how long users could not book, and any lost or wrong bookings.
- **Root cause**, and **contributing factors** (process, tooling, knowledge).
- **What went well**, and **what could be better** (detection, response, communication).
- **Actions:** each one specific, with an owner role and a date. A code fix goes through `main`, test first, with green CI.

## Example: deploy attempt 1 (2026-12-18), as a SEV2 caught before release

- **Timeline:** at 12:00 the smoke check FAILed ("12:15 refused as past"). At 12:00 the clocks were recorded and the stack rolled back with `docker compose down`. At 12:12 `TZ` was fixed in `.env`, and at 12:13 attempt 2 passed.
- **Root cause:** `.env` had a UTC+6 `TZ` and the laptop was on EST.
- **What went well:** the smoke check caught it before any user booked anything. The rollback took seconds.
- **Action:** the runbook R3 "Wrong time zone" below.

## Sources

- `operation/observability-setup/alarms.md`, `operation/observability-setup/dashboards.md`, `operation/observability-setup/slo-config.md`
- `operation/deployment-pipeline/rollback-runbook.md`, `operation/deployment-execution/deployment-log.md`
- `construction/u2-book-a-room/nfr-design/reliability-design.md`
- `construction/u5-packaging/infrastructure-design/infrastructure-specification.md`, `construction/u5-packaging/nfr-design/security-design.md`
- `incident-response-questions.md` (Q2 = A)
