# Rollback Question — U2 `u2-book-a-room` Code Generation

U2 adds schema step 2 (the no-overlap guard), so the database moves to version 2. U1's start-up code refuses to run when the stored version is newer than the build (U1 test `test_migrate_refuses_a_newer_stored_version`). The team's Deployment practice (`team.md`) says rollback is "redeploy the previous `main` commit" and that "an older build still runs against the current schema". After U2, those two cannot both hold. Three reviewers flagged this.

## Question 1
How should an older build behave on a newer database?

A) Run on it: since every step only adds, an older build logs one warning ("database schema is version 2, newer than this build's 1; running anyway because schema steps only add") and starts. This changes U1's existing test `test_migrate_refuses_a_newer_stored_version` to expect the warning instead of the refusal; you are asking for that change by choosing this (Recommended)
B) Keep refusing: rollback across a schema step means restoring a database backup taken before the deploy; U5 adds a backup step to the deploy notes and `team.md`'s rollback line is out of date
X) Other (please specify)

[Answer]: A
