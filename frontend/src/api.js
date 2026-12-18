// The one way the pages talk to the API. Returns the JSON body on 2xx; otherwise throws an
// Error whose message is the API's `detail` text, or "API not reachable" when there is none,
// and whose `status` is the HTTP status (no `status` when the API could not be reached).
// Every call carries X-User with the stored name, when there is one (BR5.2).

import { loadName } from "./name.js";

export const NOT_REACHABLE = "API not reachable";

function withName(headers) {
  const name = loadName();
  return name ? { ...headers, "X-User": name } : headers;
}

async function request(path, options) {
  let response;
  try {
    response = await fetch(path, { ...options, headers: withName(options.headers ?? {}) });
  } catch {
    throw new Error(NOT_REACHABLE);
  }

  let body;
  try {
    body = await response.json();
  } catch {
    body = undefined;
  }

  if (!response.ok) {
    const detail = typeof body?.detail === "string" ? body.detail : NOT_REACHABLE;
    const error = new Error(detail);
    // The page can act on the status (My bookings: 404 removes a row, 409 marks it started).
    error.status = response.status;
    throw error;
  }
  return body;
}

export function getJson(path) {
  return request(path, { method: "GET" });
}

export function postJson(path, data) {
  return request(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
}

// A DELETE answers 204 with no body, so this resolves to undefined on success.
export function deleteJson(path) {
  return request(path, { method: "DELETE" });
}

// POST /api/bookings with {room_id, start, end}; returns the stored booking.
export function createBooking(body) {
  return postJson("/api/bookings", body);
}

// GET /api/bookings/mine: the caller's bookings that have not ended, earliest first.
export function listMyBookings() {
  return getJson("/api/bookings/mine");
}

// DELETE /api/bookings/{id}: cancels the caller's upcoming booking.
export function cancelBooking(id) {
  return deleteJson(`/api/bookings/${encodeURIComponent(id)}`);
}

// GET /api/rooms/{id}/day?date=YYYY-MM-DD: the room's free and booked slots for that day.
export function getDay(roomId, date) {
  const query = new URLSearchParams({ date });
  return getJson(`/api/rooms/${encodeURIComponent(roomId)}/day?${query}`);
}

// GET /api/rooms/available: rooms that seat `people` and are free from start to end.
export function findRooms(people, start, end) {
  const query = new URLSearchParams({ people: String(people), start, end });
  return getJson(`/api/rooms/available?${query}`);
}
