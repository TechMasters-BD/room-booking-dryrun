# Interaction Specification — Room Booker

Sources: `mockups.md` (this folder), `aidlc/spaces/default/intents/261216-room-booking/inception/user-stories/stories.md`, `aidlc/spaces/default/intents/261216-room-booking/inception/requirements-analysis/requirements.md`.
Components are plain JavaScript React function components (PascalCase), styled only by `frontend/src/styles.css`.

## Shared rules

- **Name header**: every API call sends `X-User: <name>` from session storage. Without a name, M1 is shown and no booking call is made.
- **Errors**: when a response is not 2xx, show its JSON `detail`; if the body has no `detail` or the call fails to connect, show "API not reachable". Never show status codes or stack traces.
- **Messages**: success and error messages live in one region per page with `role="status"` (success) or `role="alert"` (error); a new action clears the previous message.
- **Buttons**: one primary button per form; disabled with changed text while its request is in flight, so a double click cannot send twice.
- **Times**: sent as `YYYY-MM-DDTHH:MM:00` built from the date and time controls; shown as `YYYY-MM-DD HH:MM`.

## Flows

```text
Flow: Book a room
Persona: Sam
Trigger: Sam opens Book
Steps:
  1. Book page -> page loads rooms -> Room select filled
  2. Book page -> Sam picks room, dates, times, presses Book -> POST /api/bookings
  3. Response 201 -> success message with link to My bookings
Success outcome: "Booked Atlas, 2026-12-21 10:00 to 11:00."
Error paths:
  - 409 -> "That room is already booked at that time." -> Sam changes times or room
  - 422 -> API detail (quarter hour, over 2 hours, end before start, start in the past) -> Sam fixes the field
  - no name -> M1 "Who are you?" -> Sam enters name, returns to Book
```

```text
Flow: Cancel a booking
Persona: Sam
Trigger: Sam presses Cancel on a row in My bookings
Steps:
  1. Row -> Cancel -> row shows "Cancel this booking?" with Yes, cancel / No; focus moves to "No"
  2. Yes, cancel -> DELETE /api/bookings/{id}
  3. Response 204 -> row removed, "Booking cancelled."; focus moves to the page heading
Error paths:
  - No or Escape -> row returns to normal; focus back on its Cancel button
  - 403 / 404 -> API detail beside the row; row stays
```

## NameGate

| Field | Value |
|---|---|
| Component | NameGate |
| Description | Asks for Sam's name and keeps it for the session (FR6.1) |
| Category | input |

### States

| State | Description | Trigger |
|---|---|---|
| default | empty name field, Continue button | no name in session storage, or Change pressed |
| focus | field focused on show | page load |
| error | "Please enter your name." under the field | Continue with blank or spaces-only name |

### Props / Inputs

| Prop | Type | Required | Default | Description |
|---|---|---|---|---|
| initialName | string | no | "" | prefill when changing the name |
| onSave | function | yes | — | called with the trimmed name |

### Responsive Behaviour

| Breakpoint | Behaviour |
|---|---|
| mobile (<768px) | full width, field and button stacked |
| tablet (768–1024px) | max width 28rem, centred |
| desktop (>1024px) | max width 28rem, centred |

### Accessibility

| Requirement | Implementation |
|---|---|
| ARIA role | native `form`; heading `h1` "Who are you?" |
| Keyboard interaction | Tab to field and button; Enter submits |
| Label / aria-label | visible `<label for="name">Your name</label>`; hint linked with `aria-describedby` |
| Contrast ratio | WCAG AA (4.5:1 text, 3:1 UI components) |
| Screen reader | error announced via `role="alert"` and `aria-invalid="true"` on the field |
| Focus management | focus in the field on show; after save, focus on the page heading |

### Usage Example

```text
<NameGate initialName={name} onSave={setName} />
```

## ApiBadge

| Field | Value |
|---|---|
| Component | ApiBadge |
| Description | Shows whether `GET /api/health` answers (FR6.6) |
| Category | feedback |

### States

| State | Description | Trigger |
|---|---|---|
| loading | "Checking API" | page load |
| default | "API connected" | health answered 200 |
| error | "API not reachable" | network failure or non-200 |

### Props / Inputs

| Prop | Type | Required | Default | Description |
|---|---|---|---|---|
| (none) | — | — | — | fetches `/api/health` once on mount |

### Responsive Behaviour

| Breakpoint | Behaviour |
|---|---|
| mobile (<768px) | wraps to its own line in the top bar |
| tablet (768–1024px) | right side of the top bar |
| desktop (>1024px) | right side of the top bar |

### Accessibility

| Requirement | Implementation |
|---|---|
| ARIA role | `role="status"` so a change is announced politely |
| Keyboard interaction | not focusable (information only) |
| Label / aria-label | the visible text is the label; the dot is `aria-hidden="true"` |
| Contrast ratio | WCAG AA (4.5:1 text, 3:1 UI components) |
| Screen reader | announces the badge text when it changes |
| Focus management | none |

### Usage Example

```text
<ApiBadge />
```

## RoomForm

| Field | Value |
|---|---|
| Component | RoomForm |
| Description | Creates a room with name and capacity (US1.1) |
| Category | input |

### States

| State | Description | Trigger |
|---|---|---|
| default | empty name, empty capacity | page load or after success |
| loading | "Adding..." on a disabled button | request in flight |
| error | API `detail` in the alert region; inputs kept | 422 or 409 |
| disabled | button disabled | request in flight |

### Props / Inputs

| Prop | Type | Required | Default | Description |
|---|---|---|---|---|
| onCreated | function | yes | — | called with the new room so the list refreshes |

### Responsive Behaviour

| Breakpoint | Behaviour |
|---|---|
| mobile (<768px) | fields stacked |
| tablet (768–1024px) | name and capacity side by side |
| desktop (>1024px) | name and capacity side by side |

### Accessibility

| Requirement | Implementation |
|---|---|
| ARIA role | native `form` inside a `section` headed `h2` "Add a room" |
| Keyboard interaction | Tab through fields; Enter submits |
| Label / aria-label | visible labels "Name" and "Capacity" |
| Contrast ratio | WCAG AA (4.5:1 text, 3:1 UI components) |
| Screen reader | success via `role="status"`, error via `role="alert"` |
| Focus management | after success, focus returns to the Name field |

### Usage Example

```text
<RoomForm onCreated={reloadRooms} />
```

## BookingForm

| Field | Value |
|---|---|
| Component | BookingForm |
| Description | Books a room for a start and end date-time (US2.1–US2.3) |
| Category | input |

### States

| State | Description | Trigger |
|---|---|---|
| loading | Room select replaced by "Loading rooms..." | page load |
| empty | "There are no rooms yet." plus link to Rooms | no rooms |
| default | form with defaults (today, next quarter hour, plus one hour) | rooms loaded |
| disabled | Book reads "Booking..." | request in flight |
| error | API `detail` in the alert region | 400, 404, 409, 422 |

### Props / Inputs

| Prop | Type | Required | Default | Description |
|---|---|---|---|---|
| rooms | array | yes | — | rooms from `GET /api/rooms` |
| initialRoomId | number | no | first room | preselected room (used by Find a room) |
| onBooked | function | no | — | called with the new booking |

### Responsive Behaviour

| Breakpoint | Behaviour |
|---|---|
| mobile (<768px) | every control on its own line |
| tablet (768–1024px) | date and time side by side |
| desktop (>1024px) | date and time side by side |

### Accessibility

| Requirement | Implementation |
|---|---|
| ARIA role | native `form`; start and end each in a `fieldset` with `legend` "Start" / "End" |
| Keyboard interaction | Tab through controls; native select and date keys; Enter submits |
| Label / aria-label | visible labels for every control; hint text linked by `aria-describedby` |
| Contrast ratio | WCAG AA (4.5:1 text, 3:1 UI components) |
| Screen reader | success via `role="status"`, error via `role="alert"` |
| Focus management | after an error, focus stays on Book; after success, on the success message link |

### Usage Example

```text
<BookingForm rooms={rooms} onBooked={showBooked} />
```

## BookingRow

| Field | Value |
|---|---|
| Component | BookingRow |
| Description | One of Sam's bookings with inline cancel confirmation (US3.2) |
| Category | display |

### States

| State | Description | Trigger |
|---|---|---|
| default | room, start, end, Cancel button | list loaded |
| confirming | "Cancel this booking?" with "Yes, cancel" and "No" | Cancel pressed |
| loading | "Cancelling..." on a disabled Yes button | DELETE in flight |
| error | API `detail` beside the row | 403, 404, 400 |

### Props / Inputs

| Prop | Type | Required | Default | Description |
|---|---|---|---|---|
| booking | object | yes | — | id, room name, start, end |
| onCancelled | function | yes | — | called with the id to remove the row |

### Responsive Behaviour

| Breakpoint | Behaviour |
|---|---|
| mobile (<768px) | table rows become stacked cards |
| tablet (768–1024px) | table row |
| desktop (>1024px) | table row |

### Accessibility

| Requirement | Implementation |
|---|---|
| ARIA role | table row; buttons are native `button` |
| Keyboard interaction | Tab to Cancel; Enter/Space opens the confirm; Escape closes it |
| Label / aria-label | Cancel has `aria-label="Cancel booking: Atlas, 2026-12-21 10:00"` |
| Contrast ratio | WCAG AA (4.5:1 text, 3:1 UI components) |
| Screen reader | the confirm text is announced when shown; "Booking cancelled." via `role="status"` |
| Focus management | on confirm, focus on "No"; on No/Escape, back to Cancel; on success, to the page heading |

### Usage Example

```text
<BookingRow booking={b} onCancelled={removeBooking} />
```

## DaySlots and RoomFinder (Should Have)

DaySlots (M5) is a display list of `{start, end, status}` rows from the day endpoint; each row reads "Free" or "Booked" as text. RoomFinder (M6) reuses the BookingForm date and time controls plus a People number input (`min="1"`), lists matching rooms, and hands the chosen room and times to BookingForm. Both follow the shared error and message rules above.
