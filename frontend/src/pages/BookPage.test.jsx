import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import BookPage from "./BookPage.jsx";
import { jsonResponse, stubFetch } from "../test/fetchMock.js";

const atlas = { id: 1, name: "Atlas", capacity: 8 };
const boreal = { id: 2, name: "Boreal", capacity: 12 };

function postedBody(fetchMock) {
  const [, options] = fetchMock.mock.calls.find(([, init]) => init?.method === "POST");
  return JSON.parse(options.body);
}

describe("BookPage", () => {
  beforeEach(() => {
    sessionStorage.setItem("roombooker.name", "Sam");
    // Only Date is faked: Monday 2026-12-21 09:50 local time, so the next quarter hour is 10:00.
    vi.useFakeTimers({ toFake: ["Date"] });
    vi.setSystemTime(new Date(2026, 11, 21, 9, 50));
  });

  afterEach(() => {
    vi.useRealTimers();
    sessionStorage.clear();
  });

  // 33. "Loading rooms..." then the room select; quarter-hour times only; end follows start
  it('shows "Loading rooms..." then the room select with name and capacity', async () => {
    let answer;
    stubFetch({ "GET /api/rooms": () => new Promise((resolve) => (answer = resolve)) });

    render(<BookPage />);

    expect(screen.getByRole("heading", { level: 1, name: "Book a room" })).toBeInTheDocument();
    expect(screen.getByText("Loading rooms...")).toBeInTheDocument();
    answer(jsonResponse(200, [atlas, boreal]));
    const roomSelect = await screen.findByLabelText("Room");
    expect(screen.queryByText("Loading rooms...")).not.toBeInTheDocument();
    expect(within(roomSelect).getAllByRole("option").map((o) => o.textContent)).toEqual([
      "Atlas (8)",
      "Boreal (12)",
    ]);
  });

  it("offers only quarter-hour times and defaults to the next quarter hour plus one hour", async () => {
    stubFetch({ "GET /api/rooms": () => jsonResponse(200, [atlas]) });

    render(<BookPage />);

    const startTime = await screen.findByLabelText("Start time");
    const times = within(startTime)
      .getAllByRole("option")
      .map((option) => option.value);
    expect(times).toHaveLength(96);
    expect(times[0]).toBe("00:00");
    expect(times[95]).toBe("23:45");
    expect(times.every((time) => /^\d\d:(00|15|30|45)$/.test(time))).toBe(true);
    expect(screen.getByLabelText("Start date")).toHaveValue("2026-12-21");
    expect(startTime).toHaveValue("10:00");
    expect(screen.getByLabelText("End date")).toHaveValue("2026-12-21");
    expect(screen.getByLabelText("End time")).toHaveValue("11:00");
  });

  it("moves the end with the start until the end is edited", async () => {
    const user = userEvent.setup();
    stubFetch({ "GET /api/rooms": () => jsonResponse(200, [atlas]) });
    render(<BookPage />);
    const startDate = await screen.findByLabelText("Start date");

    await user.clear(startDate);
    await user.type(startDate, "2026-12-23");
    await user.selectOptions(screen.getByLabelText("Start time"), "14:30");

    expect(screen.getByLabelText("End date")).toHaveValue("2026-12-23");
    expect(screen.getByLabelText("End time")).toHaveValue("15:30");

    await user.selectOptions(screen.getByLabelText("End time"), "15:00");
    await user.clear(screen.getByLabelText("End date"));
    await user.type(screen.getByLabelText("End date"), "2026-12-24");
    await user.clear(startDate);
    await user.type(startDate, "2026-12-22");
    await user.selectOptions(screen.getByLabelText("Start time"), "09:00");

    expect(screen.getByLabelText("End date")).toHaveValue("2026-12-24");
    expect(screen.getByLabelText("End time")).toHaveValue("15:00");
  });

  // 34. success shows the booking and a link to My bookings; "Booking..." while sending
  it("books the room and shows the booking with a link to My bookings", async () => {
    const user = userEvent.setup();
    let answer;
    const fetchMock = stubFetch({
      "GET /api/rooms": () => jsonResponse(200, [atlas, boreal]),
      "POST /api/bookings": () => new Promise((resolve) => (answer = resolve)),
    });
    render(<BookPage />);
    await screen.findByLabelText("Room");

    await user.click(screen.getByRole("button", { name: "Book" }));

    expect(screen.getByRole("button", { name: "Booking..." })).toBeDisabled();
    expect(postedBody(fetchMock)).toEqual({
      room_id: 1,
      start: "2026-12-21T10:00:00",
      end: "2026-12-21T11:00:00",
    });
    answer(
      jsonResponse(201, {
        id: 7,
        room_id: 1,
        room_name: "Atlas",
        user: "Sam",
        start: "2026-12-21T10:00:00",
        end: "2026-12-21T11:00:00",
      }),
    );
    const status = await screen.findByRole("status");
    expect(status).toHaveTextContent("Booked Atlas, 2026-12-21 10:00 to 11:00.");
    expect(within(status).getByRole("link", { name: "My bookings" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Book" })).toBeEnabled();
    expect(screen.getByLabelText("Room")).toBeInTheDocument();
  });

  // 35. a 409 shows the API detail in the alert region; no rooms shows a link to Rooms
  it("shows the API detail on a 409", async () => {
    const user = userEvent.setup();
    stubFetch({
      "GET /api/rooms": () => jsonResponse(200, [atlas]),
      "POST /api/bookings": () =>
        jsonResponse(409, { detail: "That room is already booked at that time." }),
    });
    render(<BookPage />);
    await screen.findByLabelText("Room");

    await user.click(screen.getByRole("button", { name: "Book" }));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "That room is already booked at that time.",
    );
    expect(screen.queryByRole("status")).not.toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Book" })).toBeEnabled();
  });

  it('shows "API not reachable" when the booking call fails', async () => {
    const user = userEvent.setup();
    stubFetch({
      "GET /api/rooms": () => jsonResponse(200, [atlas]),
      "POST /api/bookings": () => {
        throw new TypeError("Failed to fetch");
      },
    });
    render(<BookPage />);
    await screen.findByLabelText("Room");

    await user.click(screen.getByRole("button", { name: "Book" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("API not reachable");
  });

  it('shows "There are no rooms yet." with a link to Rooms and no form', async () => {
    stubFetch({ "GET /api/rooms": () => jsonResponse(200, []) });

    render(<BookPage />);

    expect(await screen.findByText("There are no rooms yet.")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Rooms" })).toHaveAttribute("href", "/");
    expect(screen.queryByRole("button", { name: "Book" })).not.toBeInTheDocument();
  });
});
