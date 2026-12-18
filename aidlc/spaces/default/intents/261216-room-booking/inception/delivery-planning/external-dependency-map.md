# External Dependency Map — Room Booker

A **Bolt** is one build pass over one piece of the work, ending in something that runs (see `bolt-plan.md`).

No outside team, external API, data hand-off or approval blocks any Bolt. The only outside items are tools and a person's actions:

| Item | Owner | Needed by | Lead time | If it slips |
|---|---|---|---|---|
| Python 3.12+, Node 24 on the mob laptop | the team | B1 | none (already set up) | B1 cannot start |
| Docker and Docker Compose on the mob laptop | the team | B4 | none | B4 deploy check waits; B1–B3 and B5 are unaffected |
| GitHub repository and Actions | the team | B4 (CI) | none | CI file is written; it runs when a person pushes |
| A person to push `main` and run the deploy | the team | after each Bolt / B4 | minutes | work stays committed locally; nothing is lost |
