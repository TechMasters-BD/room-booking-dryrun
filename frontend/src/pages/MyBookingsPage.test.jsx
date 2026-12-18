import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import App from "../App.jsx";
import MyBookingsPage from "./MyBookingsPage.jsx";
import { jsonResponse, stubFetch } from "../test/fetchMock.js";

// The browser clock is fixed at Monday 2026-12-21 14:05 local time.
const upcomingTomorrow = {
  id: 7,
  room_id: 1,
  room_name: "Atlas",
  user: "Sam",
  start: "2026-12-22T10:00:00",
  end: "2026-12-22T11:00:00",
};
const inProgress = {
  id: 8,
  room_id: 2,
  room_name: "Boreal",
  user: "Sam",
  start: "2026-12-21T14:00:00",
  end: "2026-12-21T15:30:00",
};
const upcomingToday = {
  id: 9,
  room_id: 1,
  room_name: "Atlas",
  user: "Sam",
  start: "2026-12-21T16:00:00",
  end: "2026-12-21T17:00:00",
};

function bookingRows() {
  return within(screen.getByRole("table"))
    .getAllByRole("row")
    .slice(1)
    .map((row) =>
      within(row)
        .getAllByRole("cell")
        .slice(0, 3)
        .map((cell) => cell.textContent),
    );
}

function rowFor(roomAndStart) {
  return screen.getByRole("button", { name: `Cancel booking: ${roomAndStart}` }).closest("tr");
}

async function renderLoaded(bookings, deleteRoute) {
  const routes = { "GET /api/bookings/mine": () => jsonResponse(200, bookings) };
  if (deleteRoute) Object.assign(routes, deleteRoute);
  const fetchMock = stubFetch(routes);
  render(<MyBookingsPage />);
  await screen.findByRole("table");
  return fetchMock;
}

describe("MyBookingsPage", () => {
  beforeEach(() => {
    sessionStorage.setItem("roombooker.name", "Sam");
    vi.useFakeTimers({ toFake: ["Date"] });
    vi.setSystemTime(new Date(2026, 11, 21, 14, 5));
  });

  afterEach(() => {
    vi.useRealTimers();
    sessionStorage.clear();
  });

  // 20. "Loading your bookings..." then rows earliest first, times as YYYY-MM-DD HH:MM (BR8.2)
  it('shows "Loading your bookings..." then the rows earliest first', async () => {
    let answer;
    const fetchMock = stubFetch({
      "GET /api/bookings/mine": () => new Promise((resolve) => (answer = resolve)),
    });

    render(<MyBookingsPage />);

    expect(screen.getByRole("heading", { level: 1, name: "My bookings" })).toBeInTheDocument();
    expect(screen.getByText("Loading your bookings...")).toBeInTheDocument();
    answer(jsonResponse(200, [upcomingTomorrow, inProgress, upcomingToday]));
    await screen.findByRole("table");
    expect(screen.queryByText("Loading your bookings...")).not.toBeInTheDocument();
    expect(bookingRows()).toEqual([
      ["Boreal", "2026-12-21 14:00", "2026-12-21 15:30"],
      ["Atlas", "2026-12-21 16:00", "2026-12-21 17:00"],
      ["Atlas", "2026-12-22 10:00", "2026-12-22 11:00"],
    ]);
    const [, options] = fetchMock.mock.calls[0];
    expect(options.headers["X-User"]).toBe("Sam");
  });

  // 21. empty -> "You have no bookings yet." with a link to Book (BR8.6)
  it('shows "You have no bookings yet." with a link to Book', async () => {
    stubFetch({ "GET /api/bookings/mine": () => jsonResponse(200, []) });

    render(<MyBookingsPage />);

    expect(await screen.findByText("You have no bookings yet.")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Book" })).toHaveAttribute("href", "/book");
    expect(screen.queryByRole("table")).not.toBeInTheDocument();
  });

  // 22. upcoming rows have Cancel; the in-progress row shows "In progress" (BR8.3)
  it('offers Cancel on upcoming rows and shows "In progress" on a started one', async () => {
    await renderLoaded([inProgress, upcomingToday]);

    const [startedRow, upcomingRow] = within(screen.getByRole("table")).getAllByRole("row").slice(1);
    expect(within(startedRow).getByText("In progress")).toBeInTheDocument();
    expect(within(startedRow).queryByRole("button")).not.toBeInTheDocument();
    expect(within(upcomingRow).getByRole("button", { name: /Cancel booking/ })).toBeInTheDocument();
  });

  // 23. Cancel -> confirm; No restores the row; only one row confirms at a time (BR8.4)
  it("asks to confirm in one row at a time and No restores the row", async () => {
    const user = userEvent.setup();
    const fetchMock = await renderLoaded([upcomingToday, upcomingTomorrow]);

    await user.click(screen.getByRole("button", { name: "Cancel booking: Atlas, 2026-12-21 16:00" }));
    expect(screen.getByText("Cancel this booking?")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "No" })).toHaveFocus();

    await user.click(screen.getByRole("button", { name: "Cancel booking: Atlas, 2026-12-22 10:00" }));
    expect(screen.getAllByText("Cancel this booking?")).toHaveLength(1);
    expect(
      screen.getByRole("button", { name: "Cancel booking: Atlas, 2026-12-21 16:00" }),
    ).toBeInTheDocument();

    await user.click(screen.getByRole("button", { name: "No" }));
    expect(screen.queryByText("Cancel this booking?")).not.toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: "Cancel booking: Atlas, 2026-12-22 10:00" }),
    ).toHaveFocus();
    expect(fetchMock.mock.calls.filter(([, init]) => init?.method === "DELETE")).toHaveLength(0);
  });

  // 24. Yes -> 204 removes the row and shows "Booking cancelled." (BR8.5, AC3.2.1)
  it('removes the row and shows "Booking cancelled." after a 204', async () => {
    const user = userEvent.setup();
    const fetchMock = await renderLoaded([upcomingToday, upcomingTomorrow], {
      "DELETE /api/bookings/9": () => jsonResponse(204, undefined),
    });

    await user.click(screen.getByRole("button", { name: "Cancel booking: Atlas, 2026-12-21 16:00" }));
    await user.click(screen.getByRole("button", { name: "Yes, cancel" }));

    expect(await screen.findByRole("status")).toHaveTextContent("Booking cancelled.");
    expect(bookingRows()).toEqual([["Atlas", "2026-12-22 10:00", "2026-12-22 11:00"]]);
    expect(screen.getByRole("heading", { level: 1, name: "My bookings" })).toHaveFocus();
    const [, options] = fetchMock.mock.calls.find(([, init]) => init?.method === "DELETE");
    expect(options.headers["X-User"]).toBe("Sam");
  });

  // 25. 403 -> detail next to the row, row stays (AC3.2.2)
  it("keeps the row and shows the detail next to it on a 403", async () => {
    const user = userEvent.setup();
    await renderLoaded([upcomingToday], {
      "DELETE /api/bookings/9": () =>
        jsonResponse(403, { detail: "You can only cancel your own bookings." }),
    });

    await user.click(screen.getByRole("button", { name: /Cancel booking/ }));
    await user.click(screen.getByRole("button", { name: "Yes, cancel" }));

    const row = await screen.findByRole("alert").then((alert) => alert.closest("tr"));
    expect(row).toHaveTextContent("You can only cancel your own bookings.");
    expect(rowFor("Atlas, 2026-12-21 16:00")).toBe(row);
    expect(screen.queryByRole("status")).not.toBeInTheDocument();
  });

  // 25. 409 -> the row turns "In progress" with the detail and no Cancel (NFR1.13)
  it('turns the row "In progress" with the detail on a 409', async () => {
    const user = userEvent.setup();
    await renderLoaded([upcomingToday], {
      "DELETE /api/bookings/9": () =>
        jsonResponse(409, { detail: "This booking has already started." }),
    });

    await user.click(screen.getByRole("button", { name: /Cancel booking/ }));
    await user.click(screen.getByRole("button", { name: "Yes, cancel" }));

    const alert = await screen.findByRole("alert");
    const row = alert.closest("tr");
    expect(alert).toHaveTextContent("This booking has already started.");
    expect(within(row).getByText("In progress")).toBeInTheDocument();
    expect(within(row).queryByRole("button")).not.toBeInTheDocument();
  });

  // 25. 404 -> the row is removed and the detail is shown above the list (NFR1.13, AC3.2.3)
  it("removes the row and shows the detail above the list on a 404", async () => {
    const user = userEvent.setup();
    await renderLoaded([upcomingToday, upcomingTomorrow], {
      "DELETE /api/bookings/9": () => jsonResponse(404, { detail: "Booking not found." }),
    });

    await user.click(screen.getByRole("button", { name: "Cancel booking: Atlas, 2026-12-21 16:00" }));
    await user.click(screen.getByRole("button", { name: "Yes, cancel" }));

    const alert = await screen.findByRole("alert");
    expect(alert).toHaveTextContent("Booking not found.");
    expect(alert.closest("tr")).toBeNull();
    expect(bookingRows()).toEqual([["Atlas", "2026-12-22 10:00", "2026-12-22 11:00"]]);
  });

  // 26. API down -> "API not reachable" (on load and on cancel)
  it('shows "API not reachable" when the list cannot be loaded', async () => {
    stubFetch({
      "GET /api/bookings/mine": () => {
        throw new TypeError("Failed to fetch");
      },
    });

    render(<MyBookingsPage />);

    expect(await screen.findByRole("alert")).toHaveTextContent("API not reachable");
    expect(screen.queryByText("Loading your bookings...")).not.toBeInTheDocument();
  });

  it('shows "API not reachable" next to the row when the cancel call fails', async () => {
    const user = userEvent.setup();
    await renderLoaded([upcomingToday], {
      "DELETE /api/bookings/9": () => {
        throw new TypeError("Failed to fetch");
      },
    });

    await user.click(screen.getByRole("button", { name: /Cancel booking/ }));
    await user.click(screen.getByRole("button", { name: "Yes, cancel" }));

    expect(await screen.findByRole("alert")).toHaveTextContent("API not reachable");
    expect(rowFor("Atlas, 2026-12-21 16:00")).toBeInTheDocument();
  });
});

// 26. no stored name -> the name form first (BR8.1); the top bar links to My bookings
describe("App on /my-bookings", () => {
  beforeEach(() => {
    sessionStorage.clear();
    window.history.pushState({}, "", "/my-bookings");
  });

  afterEach(() => {
    window.history.pushState({}, "", "/");
    sessionStorage.clear();
  });

  it("asks for the name first, then loads My bookings with X-User", async () => {
    const user = userEvent.setup();
    const fetchMock = stubFetch({
      "GET /api/health": () => jsonResponse(200, { status: "ok" }),
      "GET /api/bookings/mine": () => jsonResponse(200, []),
    });

    render(<App />);

    expect(screen.getByRole("heading", { level: 1, name: "Who are you?" })).toBeInTheDocument();
    expect(fetchMock.mock.calls.filter(([url]) => url === "/api/bookings/mine")).toHaveLength(0);
    const myBookingsLink = within(screen.getByRole("banner")).getByRole("link", {
      name: "My bookings",
    });
    expect(myBookingsLink).toHaveAttribute("href", "/my-bookings");
    expect(myBookingsLink).toHaveAttribute("aria-current", "page");

    await user.type(screen.getByLabelText("Your name"), "Sam");
    await user.click(screen.getByRole("button", { name: "Continue" }));

    expect(await screen.findByText("You have no bookings yet.")).toBeInTheDocument();
    const [, options] = fetchMock.mock.calls.find(([url]) => url === "/api/bookings/mine");
    expect(options.headers["X-User"]).toBe("Sam");
  });
});
