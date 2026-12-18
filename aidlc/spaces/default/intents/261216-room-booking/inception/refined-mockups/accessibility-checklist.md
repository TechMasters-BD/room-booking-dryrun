# Accessibility Checklist — Room Booker (WCAG 2.1 AA)

Target chosen in Q4: WCAG 2.1 AA, desktop first, usable down to 360px. Each item names how it is met in `mockups.md`, `interaction-spec.md` and `design-system-mapping.md`, and how it is checked.

| # | Requirement | How it is met | Check |
|---|---|---|---|
| A1 | Page language declared | `<html lang="en">` in `frontend/index.html` | inspect |
| A2 | One `h1` per page, headings in order | each page has `h1`; sections `h2` | Testing Library `getByRole('heading', {level: 1})` |
| A3 | Every input has a visible label | `label for` on all fields (Name, Capacity, Room, dates, times, People) | `getByLabelText` in Vitest tests |
| A4 | Errors identified in text | API `detail` shown in `role="alert"` with a "!" marker, not colour alone | test asserts alert text |
| A5 | Status changes announced | success in `role="status"`; ApiBadge is `role="status"` | test asserts status text |
| A6 | Text contrast at least 4.5:1 | token values in design-system-mapping.md all above 6.5:1 | contrast checker |
| A7 | Not colour alone | badge has text; day slots say "Free"/"Booked"; errors have "!" and text | review |
| A8 | Keyboard reaches everything | native links, buttons, inputs, selects only; no click-only `div` | manual Tab-through |
| A9 | Visible focus | `--focus` outline on every focusable element; no `outline: none` | manual |
| A10 | Focus managed after actions | NameGate, BookingRow and forms move focus as in interaction-spec.md | manual |
| A11 | Escape closes the cancel confirm | BookingRow handles Escape | Vitest keyboard test |
| A12 | Accessible names on repeated buttons | Cancel buttons carry the room and start in `aria-label` | test by role and name |
| A13 | Tables have headers | `th scope="col"` and `caption` | inspect |
| A14 | Reflow at 360px without horizontal scroll | stacked layout below 768px | browser at 360px wide |
| A15 | Target size at least 44px | buttons and links styled to 44px min height | inspect |
| A16 | No time limits, no flashing, reduced motion | none used; `prefers-reduced-motion` respected | review |
| A17 | Form submission is explicit | every form submits only on its button or Enter | review |

Known limits: no screen reader test is planned beyond the Testing Library role and name queries; a manual keyboard pass is done at the U1 checkpoint and when each page lands.
