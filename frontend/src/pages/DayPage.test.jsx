import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import App from "../App.jsx";
import DayPage from "./DayPage.jsx";
import { jsonResponse, stubFetch } from "../test/fetchMock.js";

const atlas = { id: 1, name: "Atlas", capacity: 10 };
const boreal = { id: 2, name: "Boreal", capacity: 12 };

const dayOfAtlas = [
  { start: "2026-12-21T00:00:00", end: "2026-12-21T10:00:00", status: "free" },
  { start: "2026-12-21T10:00:00", end: "2026-12-21T11:00:00", status: "booked" },
  { start: "2026-12-21T11:00:00", end: "2026-12-22T00:00:00", status: "free" },
];

function slotRows() {
  return screen.getAllByRole("listitem").map((item) => item.textContent.replace(/\s+/g, " "));
}

describe("DayPage", () => {
  beforeEach(() => {
    // Only Date is faked: Monday 2026-12-21 09:05 local time.
    vi.useFakeTimers({ toFake: ["Date"] });
    vi.setSystemTime(new Date(2026, 11, 21, 9, 5));
  });

  afterEach(() => {
    vi.useRealTimers();
    sessionStorage.clear();
  });

  // 19. room select from the room list, date defaults to today; Show -> "Loading the day..."
  //     then one row per slot; no X-User is sent (no name needed)
  it('shows "Loading the day..." then the slots of the chosen room and date', async () => {
    const user = userEvent.setup();
    let answer;
    const fetchMock = stubFetch({
      "GET /api/rooms": () => jsonResponse(200, [atlas, boreal]),
      "GET /api/rooms/2/day?date=2026-12-21": () => new Promise((resolve) => (answer = resolve)),
    });
    render(<DayPage />);

    expect(screen.getByRole("heading", { level: 1, name: "Room day" })).toBeInTheDocument();
    const roomSelect = screen.getByLabelText("Room");
    await within(roomSelect).findByRole("option", { name: "Atlas" });
    expect(within(roomSelect).getAllByRole("option").map((o) => o.textContent)).toEqual([
      "Atlas",
      "Boreal",
    ]);
    expect(screen.getByLabelText("Date")).toHaveValue("2026-12-21");

    await user.selectOptions(roomSelect, "2");
    await user.click(screen.getByRole("button", { name: "Show" }));

    expect(screen.getByRole("button", { name: "Loading..." })).toBeDisabled();
    expect(screen.getByText("Loading the day...")).toBeInTheDocument();
    answer(jsonResponse(200, dayOfAtlas));
    await screen.findAllByRole("listitem");
    expect(slotRows()).toEqual(["00:00 - 10:00 Free", "10:00 - 11:00 Booked", "11:00 - 24:00 Free"]);
    expect(screen.queryByText("Loading the day...")).not.toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Show" })).toBeEnabled();
    const [, options] = fetchMock.mock.calls.find(([url]) => url.includes("/day"));
    expect(options.headers["X-User"]).toBeUndefined();
  });

  it("asks for the day the person picks", async () => {
    const user = userEvent.setup();
    const fetchMock = stubFetch({
      "GET /api/rooms": () => jsonResponse(200, [atlas]),
      "GET /api/rooms/1/day?date=2026-12-24": () => jsonResponse(200, dayOfAtlas),
    });
    render(<DayPage />);
    await within(screen.getByLabelText("Room")).findByRole("option", { name: "Atlas" });

    await user.clear(screen.getByLabelText("Date"));
    await user.type(screen.getByLabelText("Date"), "2026-12-24");
    await user.click(screen.getByRole("button", { name: "Show" }));

    await screen.findAllByRole("listitem");
    expect(fetchMock.mock.calls.map(([url]) => url)).toContain("/api/rooms/1/day?date=2026-12-24");
  });

  // 20. a single free slot -> "Free all day (00:00 - 24:00)"
  it('shows "Free all day (00:00 - 24:00)" for a day with no booking', async () => {
    const user = userEvent.setup();
    stubFetch({
      "GET /api/rooms": () => jsonResponse(200, [atlas]),
      "GET /api/rooms/1/day?date=2026-12-21": () =>
        jsonResponse(200, [
          { start: "2026-12-21T00:00:00", end: "2026-12-22T00:00:00", status: "free" },
        ]),
    });
    render(<DayPage />);
    await within(screen.getByLabelText("Room")).findByRole("option", { name: "Atlas" });

    await user.click(screen.getByRole("button", { name: "Show" }));

    expect(await screen.findByText("Free all day (00:00 - 24:00)")).toBeInTheDocument();
  });

  // 20. no rooms -> "No rooms yet." with a link to Rooms; Show stays disabled
  it('shows "No rooms yet." with a link to Rooms and Show disabled', async () => {
    stubFetch({ "GET /api/rooms": () => jsonResponse(200, []) });

    render(<DayPage />);

    expect(await screen.findByText("No rooms yet.")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Rooms" })).toHaveAttribute("href", "/");
    expect(screen.getByRole("button", { name: "Show" })).toBeDisabled();
  });

  // 20. a failed room list shows "API not reachable" (or the detail); Show stays disabled
  it('shows "API not reachable" when the room list cannot be loaded', async () => {
    stubFetch({
      "GET /api/rooms": () => {
        throw new TypeError("Failed to fetch");
      },
    });

    render(<DayPage />);

    expect(await screen.findByRole("alert")).toHaveTextContent("API not reachable");
    expect(screen.getByRole("button", { name: "Show" })).toBeDisabled();
  });

  // 20. a failed day shows the API detail and clears the previous list
  it("shows the API detail when the day cannot be loaded and clears the old list", async () => {
    const user = userEvent.setup();
    let dayAnswer = () => jsonResponse(200, dayOfAtlas);
    stubFetch({
      "GET /api/rooms": () => jsonResponse(200, [atlas]),
      "GET /api/rooms/1/day?date=2026-12-21": () => dayAnswer(),
    });
    render(<DayPage />);
    await within(screen.getByLabelText("Room")).findByRole("option", { name: "Atlas" });
    await user.click(screen.getByRole("button", { name: "Show" }));
    await screen.findAllByRole("listitem");

    dayAnswer = () => jsonResponse(404, { detail: "Room not found." });
    await user.click(screen.getByRole("button", { name: "Show" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("Room not found.");
    expect(screen.queryByRole("listitem")).not.toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Show" })).toBeEnabled();
  });
});

// 19. the Day view opens with no stored name and shows no name form (Q3 = A);
// 25. the top bar shows Day and Find, with aria-current on the current page
describe("App on /day", () => {
  beforeEach(() => {
    sessionStorage.clear();
    window.history.pushState({}, "", "/day");
  });

  afterEach(() => {
    window.history.pushState({}, "", "/");
    sessionStorage.clear();
  });

  it("opens the Day view without asking for a name", async () => {
    stubFetch({
      "GET /api/health": () => jsonResponse(200, { status: "ok" }),
      "GET /api/rooms": () => jsonResponse(200, [atlas]),
    });

    render(<App />);

    expect(screen.getByRole("heading", { level: 1, name: "Room day" })).toBeInTheDocument();
    expect(screen.queryByRole("heading", { name: "Who are you?" })).not.toBeInTheDocument();
    await within(screen.getByLabelText("Room")).findByRole("option", { name: "Atlas" });
    const nav = within(screen.getByRole("banner"));
    expect(nav.getByRole("link", { name: "Day" })).toHaveAttribute("href", "/day");
    expect(nav.getByRole("link", { name: "Day" })).toHaveAttribute("aria-current", "page");
    expect(nav.getByRole("link", { name: "Find" })).toHaveAttribute("href", "/find");
    expect(nav.getByRole("link", { name: "Find" })).not.toHaveAttribute("aria-current");
  });
});
