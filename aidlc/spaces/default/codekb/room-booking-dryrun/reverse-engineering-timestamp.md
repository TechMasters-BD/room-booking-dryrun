# Reverse Engineering Timestamp

## Run Record

- Date: 2026-12-20T10:02:54Z
- Commit: 39cf6c46d46efdeb8b395129f26a2020a600d48a
- Intent: frontend-restyle (express scope, Minimal depth)
- Kind of run: full first scan (no prior code knowledge base for this repo)
- **Verified deeply:**
  - everything people wrote in `frontend/` (all of `src/`, configuration, nginx, Dockerfile)
  - `backend/roombooker/`, `backend/pyproject.toml`, `backend/Dockerfile`
  - `backend/tests/`: every module's test functions and parametrisations, and `conftest.py` in full
  - `backend/scripts/`: contracts and docstrings
  - `docs/`: all Markdown, plus the three HTML mockups
  - `Makefile`, `docker-compose.yml`, `.github/workflows/ci.yml`, `README.md`, and the project's own `.gitignore` and `.gitattributes` lines
- **Skimmed:** the mockup PNG renders (the HTML sources were read instead), `frontend/package-lock.json` (exact versions come from `package.json`), and the env template, which was not opened because the session's permission rules deny it.

## Scope of Analysis

```yaml
scope_version: 1
kind: full
intent: frontend-restyle
fingerprint: 3d386c23a3c0f9c20badb9c87106761b3c3b12bc
analyzed:
  paths:
    - ./
  components:
    - App
    - TopBar
    - ApiBadge
    - NameGate
    - RoomsPage
    - RoomForm
    - BookPage
    - BookingForm
    - MyBookingsPage
    - BookingRow
    - DayPage
    - DaySlots
    - FindPage
    - RoomFinder
    - api.js
    - name.js
    - times.js
    - styles.css
    - api
    - rooms
    - bookings
    - availability
    - db
    - smoke_check
    - watch_health
    - pg_overlap_check
    - web image
    - api image
    - compose deploy
    - CI workflow
    - Makefile
shallow:
  paths:
    - docs/ui/book-a-room.png
    - docs/ui/rooms.png
    - docs/ui/my-bookings.png
    - frontend/package-lock.json
```
