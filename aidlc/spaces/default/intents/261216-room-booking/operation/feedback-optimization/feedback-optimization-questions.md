# Feedback & Optimization Questions

## Already known

- **SLO:** the poller's report reads 100.0% (5 of 5 office-hour checks), target 99%, met. That's only 5 checks, from the 5-second trial run, so it's too few to judge. Latency: p95 under 200 ms on every route in the load test. There have been no 5xx lines in the live API log since the deploy.
- **Cost:** no cloud account, so no bill. Room Booker uses only the mob laptop's disk: its images, about 4.4 KB of backups, and the `pgdata` volume.
- **Drift:** the live deploy runs `7727413` (tag `deployed`). The working tree holds uncommitted changes the deploy doesn't have yet:
  - the deadlock fix (`db.py`, plus its two tests);
  - the log cap in `docker-compose.yml`. The live containers still use Docker's default `local` log driver;
  - the poller `watch_health.py` and its tests;
  - the `docs/deploy.md` updates, and the AI-DLC records.
- **Manual steps (toil):** the morning backup, and starting the poller again after a reboot (runbook R6). Both are typed by hand.
- **Open items from earlier stages:**
  - P1.2 (the Rooms page shows data within 1 s) is unverified in a browser.
  - The team channel names are placeholders.
  - The RTO and RPO have not been drilled.
  - The room list should get paging once there are more than about 500 rooms.

## Question 1

What should come first in the next cycle (the feedback loop)?

A. Ship what's ready: commit the work on `main` (the person pushes), wait for green CI, and redeploy, so the deadlock fix and log cap go live. Then run one restore drill to time the RTO, and do the P1.2 browser check. Paging and the other items wait in the backlog (Recommended)
B. The same, but also put room-list paging in the next cycle now
X. Other (please specify)

[Answer]: A

## Question 2

How should the two manual daily steps (morning backup, restarting the poller after a reboot) be handled?

A. Keep them manual and documented for this workshop app. Put "a `make backup` and `make watch` shortcut" in the backlog (Recommended)
B. Add the `make backup` and `make watch` shortcuts now, test first, before this stage closes
X. Other (please specify)

[Answer]: A

## Consolidated Summary Confirmation

- **Next cycle, first (Q1 = A):**
  1. Commit the work on `main` (the person pushes).
  2. Green CI. The `postgres` job now runs the same-slot check.
  3. Redeploy with `docs/deploy.md`, so the deadlock fix and the log cap go live.
  4. One timed restore drill on a throwaway copy, to measure the RTO.
  5. The P1.2 browser check.
- **Backlog:**
  - room-list paging (when there are more than about 500 rooms, or the A5 check on it reaches 150 ms);
  - replacing the placeholder channel names;
  - `make backup` and `make watch` shortcuts.
- **Manual steps (Q2 = A):** the morning backup and the poller restart stay manual and documented (`docs/deploy.md`, runbook R6). No code changes in this stage.
- **Files to write:**
  - `slo-report.md`: 100% from too few checks, so the trend isn't known yet; latency met; no error budget used.
  - `cost-analysis.md`: no cloud cost; the laptop's disk only.
  - `drift-report.md`: live `7727413` against the uncommitted changes; the log driver; no config drift otherwise.
  - `feedback-loop.md`: the priorities above, plus what the next Ideation cycle should hear.

Does this all look correct before I generate the artifact?

- Looks correct
- Request changes

[Answer]: Looks correct
