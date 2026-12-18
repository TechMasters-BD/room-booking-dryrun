# Design System Mapping — Room Booker

There is no existing design system and the team forbids a CSS framework or UI kit (project rule). The "design system" is a small set of native HTML elements and CSS custom properties in `frontend/src/styles.css`.

## Tokens (CSS custom properties on `:root`)

| Token | Value | Use |
|---|---|---|
| `--color-text` | `#1f2933` | body text (contrast 14.8:1 on white) |
| `--color-muted` | `#52606d` | hints (contrast 6.6:1 on white) |
| `--color-bg` | `#ffffff` | page background |
| `--color-surface` | `#f5f7fa` | top bar, table header |
| `--color-primary` | `#1d4ed8` | primary buttons, links, focus ring (contrast 6.7:1 on white) |
| `--color-error` | `#b42318` | error text and marker (contrast 6.5:1 on white) |
| `--color-ok` | `#166534` | "API connected" dot and success text (contrast 7.1:1 on white) |
| `--space-1` … `--space-5` | 4, 8, 16, 24, 32 px | spacing scale |
| `--radius` | 4px | buttons and inputs |
| `--font` | `system-ui, sans-serif` | all text, base 16px |
| `--focus` | `2px solid var(--color-primary)` with 2px offset | every focusable element |

## Elements

| UI need | Element | Class |
|---|---|---|
| top bar | `header` > `nav` > links | `.topbar` |
| page title | `h1` | — |
| section title | `h2` | — |
| form field | `label` + `input` / `select` | `.field` |
| field hint | `p` | `.hint` |
| primary action | `button type="submit"` | `.btn-primary` |
| secondary action | `button type="button"` | `.btn` |
| destructive confirm | `button` | `.btn-danger` (text "Yes, cancel") |
| list of rooms / bookings | `table` with `caption`, `th scope="col"` | `.table` |
| message region | `p role="status"` / `p role="alert"` | `.msg-ok` / `.msg-error` |
| API badge | `span role="status"` with dot `span aria-hidden="true"` | `.badge` |

## Responsive rules

- Content max width 60rem, centred.
- Below 768px: form fields stack; tables become stacked cards (`display: block` rows with labels); top bar links wrap.
- Minimum width supported: 360px, no horizontal scroll.
- Buttons and links at least 44px tall.
- Animations: none beyond a colour change on hover; `prefers-reduced-motion` respected.

## Mapping to components

| Component (interaction-spec.md) | Elements used |
|---|---|
| NameGate | `form`, `.field`, `.hint`, `.btn-primary`, `.msg-error` |
| ApiBadge | `.badge` |
| RoomForm | `form`, `.field`, `.btn-primary`, `.msg-ok`, `.msg-error` |
| BookingForm | `form`, `fieldset`, `.field`, `.hint`, `.btn-primary`, messages |
| BookingRow | `.table` row, `.btn`, `.btn-danger` |
| DaySlots, RoomFinder | `.table`, `form`, `.field`, `.btn-primary` |
