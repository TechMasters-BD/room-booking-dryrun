# Project-Level Rules

> Project-specific specialisation and corrections. Loaded after `org.md` and
> `team.md` as strict-additive guidance.
> Populated by practices-discovery and the self-learning loop.
>
> Use sparingly: most teams don't need a project layer. Reach for it
> only when this specific project needs stable, durable guidance beyond the
> team practice (for example, package-specific release checks or an additional
> regression suite for a legacy component).

## Way of Working

<!-- Project-specific specialisation. Example: -->
<!-- This monorepo requires package-scoped branch names and a package owner -->
<!-- review in addition to the team's normal merge policy. -->
<!-- A project that merges into another branch than team.md names says so on its own line, read before team.md's: -->
<!-- - **Integration branch**: develop -->

## Walking Skeleton

<!-- Project-specific specialisation. Example: -->
<!-- The walking skeleton must exercise the legacy service adapter as well -->
<!-- as the new service boundary. -->

## Testing Posture

<!-- Project-specific specialisation. -->

- In Build and Test, run the PostgreSQL checks against a throwaway PostgreSQL started with Docker from the project's Compose file, under its own project name so the deploy's data volume is never touched; show each docker command before running it, then stop and remove the container and its volume. This is the one allowed use of Docker outside the deploy. (learned 2026-12-18) <!-- cid:261216-room-booking:build-and-test:ec54b96ae5c1516e9ac5d7ca8d480d78e33d2f25a35fc6a42c28a3796e780897 -->

## Guard Policy

<!-- Project-specific. Mode: strict, relaxed, or off. Strict here holds for every intent, whatever one person asks in chat; relaxed or off here applies to every intent whose policy came from its scope, unless the person sets another; changing this line changes it. A section under the retired Change Control heading, written by an earlier release, is still read. -->

## Deployment

<!-- Project-specific specialisation. -->

## Code Style

<!-- Project-specific specialisation. -->

## Tech Stack

<!-- Technology choices locked for this project. -->

## Decided

<!-- Decisions made in earlier stages that should not be re-asked. -->
<!-- Format: DECIDED: [decision] (Stage [slug], [date]) -->

## Scope Overrides

<!-- Custom scope rules for this project. -->

## Forbidden

<!-- Populated by practices-discovery affirmation gate. -->
<!-- Format: - NEVER [behavior] (affirmed [date]) -->
<!-- Example: - NEVER throw exceptions across service layer boundaries (affirmed 2026-05-17) -->

- NEVER use `requests`. (affirmed 2026-12-16)

- NEVER use an ORM for the booking rule. (affirmed 2026-12-16)

- NEVER use a CSS framework or UI kit. (affirmed 2026-12-16)

- NEVER use TypeScript. (affirmed 2026-12-16)

- NEVER use Docker for local development; Docker is only for the deploy on the mob laptop. (affirmed 2026-12-16)

- NEVER change an existing test assertion to make a test pass. (affirmed 2026-12-16)

## Mandated

<!-- Populated by practices-discovery affirmation gate. -->
<!-- Format: - ALWAYS [behavior] (affirmed [date]) -->
<!-- Example: - ALWAYS use Result<T,E> for fallible operations in service layer (affirmed 2026-05-17) -->

- ALWAYS have the database itself enforce that bookings never overlap, on SQLite and on PostgreSQL, not only a check in Python before inserting. (affirmed 2026-12-16)

- ALWAYS return errors from every endpoint as JSON `{"detail": "<message>"}`. (affirmed 2026-12-16)

- ALWAYS use `httpx` as the only HTTP client. (affirmed 2026-12-16)

- ALWAYS use plain SQL with a database constraint for the booking rule. (affirmed 2026-12-16)

- ALWAYS write styles as plain CSS in `frontend/src/styles.css`. (affirmed 2026-12-16)

- ALWAYS write the frontend in plain JavaScript. (affirmed 2026-12-16)

- ALWAYS name incident contacts (responders, escalation, channels) by role only, with no personal names or contact details, because this repository is public; mark any channel name as a placeholder to replace for real use. (learned 2026-12-18) <!-- cid:261216-room-booking:incident-response:a99da87fafa3b11a0fdc035ad8cbd91052f2a19f8d017cf4545105b4f968f0b0 -->

## Corrections

<!-- Project-specific corrections from human feedback. -->
<!-- Format: NEVER/ALWAYS [behavior] (learned [date]) -->
