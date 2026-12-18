# Escalation Matrix — Room Booker

**Roles only.** This repository is public, so no personal names, phone numbers or e-mail addresses are recorded here.

## Contacts

| Role | Who | How to reach |
|---|---|---|
| First responder | the mob's **driver** at the time. The rota follows the mob's driver rotation | at the mob laptop |
| Escalation | the **rest of the mob**, as a group | team chat `#room-booker-team` **(PLACEHOLDER: replace with the real channel)** |
| Team lead | the **workshop facilitator**: decides on any data restore (`docker compose down -v` plus restoring a backup) | team chat `#room-booker-team` **(PLACEHOLDER)** |
| Office users | everyone who books rooms | users' channel `#room-booker-users` **(PLACEHOLDER: replace with the real channel)** |

When the driver changes, the incoming driver takes over any open incident at the handover. The outgoing driver tells them what is open and what has been tried.

## Severity and escalation

| Severity | Meaning | First responder acts within | Escalate to the mob | Escalate to the facilitator | Tell office users |
|---|---|---|---|---|---|
| **SEV1** | the app is down (alarm A1), or data is lost or wrong | 15 min (office hours) | at once, when declared | at once if data may be lost or wrong; otherwise after 30 min unresolved | at once: "Room Booker is down, please hold bookings; next update in 30 min" |
| **SEV2** | a main feature is broken (booking, My bookings, availability), or a deploy check failed after a release | 30 min | after 30 min unresolved | after 1 h unresolved | if users notice it |
| **SEV3** | something minor or slow (a latency spot check at 200 ms or more, one-off 5xx lines) | the same office day | if not fixed that day | — | no |

The RTO is 1 office hour. A SEV1 still open after 1 hour has missed it, and the facilitator decides the next step: keep going, roll back, or restore.

## Sources

- `operation/observability-setup/alarms.md`, `operation/observability-setup/dashboards.md`
- `construction/u2-book-a-room/nfr-design/reliability-design.md`, `construction/u5-packaging/nfr-design/security-design.md`
- `construction/u5-packaging/infrastructure-design/infrastructure-specification.md`
- `incident-response-questions.md` (Q1 = A, Q3: roles only, channels are placeholders)
