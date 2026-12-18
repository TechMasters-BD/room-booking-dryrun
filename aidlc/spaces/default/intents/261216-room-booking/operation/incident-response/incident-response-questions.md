# Incident Response Questions

## Already known

- **Likely failure modes** come from the reliability and monitoring designs and from the first deploy:
  - API down: the page says "API not reachable" and nginx answers 503 JSON.
  - Database down or unhealthy.
  - Wrong `TZ`: bookings are refused as being in the past. This happened in deploy attempt 1.
  - A bad deploy.
  - The laptop's disk fills up.
  - The laptop reboots or is shut, so the app and the poller are off.
  - Data damaged by a bad schema step.
- **Automatic recovery that already exists:**
  - `restart: unless-stopped` on all three services.
  - nginx finds a restarted API again within 10 s.
  - The API refuses to start with one clear line if its schema step fails.
- **Alarms** A1–A5 (`operation/observability-setup/alarms.md`) are seen in the laptop's terminals. Nobody is paged.
- **Rollback and restore** are in `operation/deployment-pipeline/rollback-runbook.md`.

The team's rules say every runbook must name an escalation path with contact details. No names or contact routes are on record anywhere, so they are needed from you.

## Question 1

Who responds, who do they escalate to, and how is the office told?

A. The person who deployed (or whoever is on the mob laptop) responds first. They escalate to the rest of the mob in the team chat, and the team lead decides on a data restore. Office users are told through the same chat. The runbook gets a contact table with role, name and how to reach them, and you give me the names and the chat to put in it (Recommended)
B. Same roles, but leave the names and the channel as fill-in cells for the team to complete later
X. Other (please specify, for example the names and the channel now)

[Answer]: A

## Question 2

What recovery targets (RTO / RPO) should the app have?

A. RTO 1 office hour, RPO 1 office day. Besides the backup taken at each deploy, the person on the laptop takes one backup each office morning, using the command in `docs/deploy.md` (Recommended)
B. RTO 4 office hours, RPO "since the last deploy". Backups are taken only when deploying, as now
X. Other (please specify)

[Answer]: A

## Question 3 (follow-up to Q1 = A)

Who should go in the contact table, and where is the team chat? For each role, give the name and how to reach them: first responder (whoever is on the mob laptop), the rest of the mob, the team lead, and the office users' channel.

[Answer]: Use roles only, no personal names or contact details, because this repository is public.
- First responder: whoever is the mob's driver at the time (a rota that follows the mob's driver rotation).
- Escalation: the rest of the mob, as a group.
- Team lead: the workshop facilitator, who decides on any data restore.
- Team chat: #room-booker-team (placeholder channel name).
- Office users' channel: #room-booker-users (placeholder channel name).
Mark the channel names as placeholders to replace for real use.

## Consolidated Summary Confirmation

- **Roles only.** There are no personal names or contact details, because the repository is public.
- **Responders:**
  - **First responder:** the mob's current driver, on a rota that follows the driver rotation.
  - **Escalation:** the rest of the mob, as a group.
  - **Workshop facilitator:** acts as team lead and decides on any data restore.
- **Channels** (both are PLACEHOLDER names, to replace for real use):
  - team chat `#room-booker-team`;
  - office users `#room-booker-users`.
- **Targets:** RTO 1 office hour and RPO 1 office day. The driver takes a backup each office morning with the `docs/deploy.md` command, in addition to the backup at each deploy.
- **Severity levels:** SEV1 means the app is down or data is lost or wrong. SEV2 means a main feature is broken, for example booking. SEV3 means something minor or slow. A post-incident review is written for SEV1 and SEV2.
- **Runbooks:** API down, database down, wrong `TZ`, bad deploy, disk full, laptop rebooted (with the poller off), and data damaged (restore). Each one ends with its escalation step.
- **Recovery already automatic:** the `restart: unless-stopped` policy and nginx's re-resolve. Nothing more is added, because there is no tooling to run a fix in a loop.
- **Files to write:** `runbooks.md`, `incident-plan.md` and `escalation-matrix.md`. `docs/deploy.md` gains one "Every office morning" backup line.

Does this all look correct before I generate the artifact?

- Looks correct
- Request changes

[Answer]: Looks correct
