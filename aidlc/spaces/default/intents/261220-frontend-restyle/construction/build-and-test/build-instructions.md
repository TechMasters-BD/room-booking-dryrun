# Build Instructions: Frontend restyle

## Dependencies

- Python 3.12 and Node 24, as for the rest of Room Booker. This work adds no dependency.
- One-time setup from the workspace root: `make setup`. It creates `backend/.venv`, installs the backend with its dev extras, and runs `npm ci` in `frontend/`.

## Environment

- Nothing new. No environment variable or config file changed.
- At runtime the stylesheet fetches Inter from `https://fonts.googleapis.com`. If the browser cannot reach it, the system font is used.

## Build and verify (workspace root)

```bash
make verify
```

This runs, stopping at the first failure:

1. `cd backend && .venv/bin/ruff check .`
2. `cd backend && .venv/bin/python -m pytest`
3. `cd frontend && npx vitest run`
4. `cd frontend && npx vite build`, which writes `frontend/dist/`

The frontend part on its own:

```bash
cd frontend && npx vitest run
```

```bash
cd frontend && npx vite build
```

## Checking it by eye

1. Run `make backend` and `make frontend`, then open http://localhost:5173.
2. Or, after a build, run `cd frontend && npx vite preview --port 4173` with the API on port 8000.
3. Check:
   - the white header with pill links in the order Book, Rooms, My bookings, Day, Find;
   - "API connected" in the header;
   - grey page background, white cards, 44px inputs, blue buttons.

## Troubleshooting

- **Text shows in the system font, not Inter**: the browser could not reach Google Fonts. This is the planned fallback (NFR5) and nothing breaks.
- **`styles.test.js` fails with "The URL must be of scheme file"**: the `// @vitest-environment node` line at the top of the file was removed. Put it back.
