# Team Allocation — Room Booker

A **Bolt** is one build pass over one piece of the work, ending in something that runs (see `bolt-plan.md`). A **mob** is the whole team working on one thing at one computer, one person typing while the others direct.

There was no Team Formation stage (workshop scope), so one mob builds everything:

| Bolt | Unit | Built by | Reviewed by |
|---|---|---|---|
| B1 | U1 `u1-skeleton` | AI developer (aidlc-developer-agent) | the workshop mob, live at each checkpoint |
| B2 | U2 `u2-book-a-room` | AI developer | the workshop mob |
| B3 | U3 `u3-my-bookings` | AI developer | the workshop mob |
| B4 | U5 `u5-packaging` | AI developer | the workshop mob; a person runs the Compose deploy |
| B5 | U4 `u4-availability` | AI developer | the workshop mob |

- Work happens on the mob laptop, on `main`, one Bolt at a time.
- The AI never pushes or deploys; a person pushes `main` and runs `docker compose up` (team practice).
- One team, so there is no cross-team board.
