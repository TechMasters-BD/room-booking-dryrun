import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import RoomFinder from "./RoomFinder.jsx";
import { jsonResponse, stubFetch } from "../test/fetchMock.js";

const atlas = { id: 1, name: "Atlas", capacity: 10 };
const boreal = { id: 3, name: "Boreal", capacity: 12 };
const SEARCH =
  "/api/rooms/available?people=8&start=2026-12-21T10%3A00%3A00&end=2026-12-21T11%3A00%3A00";

function resultRows() {
  return within(screen.getByTestId("room-finder-results"))
    .queryAllByRole("listitem")
    .map((item) => item.textContent.replace(/\s+/g, " ").trim());
}

function rowOf(name) {
  return within(screen.getByTestId("room-finder-results"))
    .getAllByRole("listitem")
    .find((item) => item.textContent.startsWith(name));
}

function postedBody(fetchMock) {
  const [, options] = fetchMock.mock.calls.find(([, init]) => init?.method === "POST");
  return JSON.parse(options.body);
}

// Fill People 8 and 2026-12-21 10:00 to 11:00 (the end follows the start), then press Find.
async function search(user) {
  await user.type(screen.getByLabelText("People"), "8");
  await user.selectOptions(screen.getByLabelText("Start time"), "10:00");
  await user.click(screen.getByRole("button", { name: "Find" }));
}

async function searchAndList(user, bookRoute) {
  const routes = { [`GET ${SEARCH}`]: () => jsonResponse(200, [atlas, boreal]) };
  if (bookRoute) routes["POST /api/bookings"] = bookRoute;
  const fetchMock = stubFetch(routes);
  render(<RoomFinder />);
  await search(user);
  await screen.findAllByRole("listitem");
  return fetchMock;
}

describe("RoomFinder", () => {
  beforeEach(() => {
    sessionStorage.setItem("roombooker.name", "Sam");
    // Only Date is faked: Monday 2026-12-21 09:05 local time.
    vi.useFakeTimers({ toFake: ["Date"] });
    vi.setSystemTime(new Date(2026, 11, 21, 9, 5));
  });

  afterEach(() => {
    vi.useRealTimers();
    sessionStorage.clear();
  });

  // 22. Find -> "Finding rooms..." then one row per room: name, "N seats", "Book this room"
  it('shows "Finding rooms..." then each room with its seats and "Book this room"', async () => {
    const user = userEvent.setup();
    let answer;
    const fetchMock = stubFetch({
      [`GET ${SEARCH}`]: () => new Promise((resolve) => (answer = resolve)),
    });
    render(<RoomFinder />);

    expect(screen.getByLabelText("Start date")).toHaveValue("2026-12-21");
    await search(user);

    expect(screen.getByRole("button", { name: "Finding..." })).toBeDisabled();
    expect(screen.getByText("Finding rooms...")).toBeInTheDocument();
    expect(screen.getByLabelText("End time")).toHaveValue("11:00");
    answer(jsonResponse(200, [atlas, boreal]));
    await screen.findAllByRole("listitem");
    expect(resultRows()).toEqual([
      "Atlas 10 seats Book this room",
      "Boreal 12 seats Book this room",
    ]);
    expect(screen.queryByText("Finding rooms...")).not.toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Find" })).toBeEnabled();
    expect(fetchMock.mock.calls[0][0]).toBe(SEARCH);
  });

  // 22. no room -> "No room is free for 8 people at that time." (AC4.2.2)
  it('shows "No room is free for 8 people at that time." for an empty answer', async () => {
    const user = userEvent.setup();
    stubFetch({ [`GET ${SEARCH}`]: () => jsonResponse(200, []) });
    render(<RoomFinder />);

    await search(user);

    expect(
      await screen.findByText("No room is free for 8 people at that time."),
    ).toBeInTheDocument();
  });

  // 22. a 422 shows its detail
  it("shows the API detail on a 422", async () => {
    const user = userEvent.setup();
    stubFetch({
      [`GET ${SEARCH}`]: () =>
        jsonResponse(422, { detail: "A booking cannot start in the past." }),
    });
    render(<RoomFinder />);

    await search(user);

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "A booking cannot start in the past.",
    );
  });

  // 23. Book this room -> "Booking..." while sent with X-User, the room and the searched times;
  //     201 -> "Booked Atlas, ..." with a link to My bookings, and the row is removed
  it("books the room straight away and removes its row after a 201", async () => {
    const user = userEvent.setup();
    let answer;
    const fetchMock = await searchAndList(user, () => new Promise((resolve) => (answer = resolve)));

    await user.click(within(rowOf("Atlas")).getByRole("button"));

    expect(within(rowOf("Atlas")).getByRole("button")).toHaveTextContent("Booking...");
    expect(within(rowOf("Atlas")).getByRole("button")).toBeDisabled();
    expect(within(rowOf("Boreal")).getByRole("button")).toBeDisabled();
    expect(postedBody(fetchMock)).toEqual({
      room_id: 1,
      start: "2026-12-21T10:00:00",
      end: "2026-12-21T11:00:00",
    });
    const [, options] = fetchMock.mock.calls.find(([, init]) => init?.method === "POST");
    expect(options.headers["X-User"]).toBe("Sam");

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
    expect(within(status).getByRole("link", { name: "My bookings" })).toHaveAttribute(
      "href",
      "/my-bookings",
    );
    expect(resultRows()).toEqual(["Boreal 12 seats Book this room"]);
    expect(within(rowOf("Boreal")).getByRole("button")).toBeEnabled();
  });

  // 23. 409 -> "That room is already booked at that time." and the row is removed
  it("removes the row and shows the 409 message", async () => {
    const user = userEvent.setup();
    await searchAndList(user, () =>
      jsonResponse(409, { detail: "That room is already booked at that time." }),
    );

    await user.click(within(rowOf("Atlas")).getByRole("button"));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "That room is already booked at that time.",
    );
    expect(resultRows()).toEqual(["Boreal 12 seats Book this room"]);
  });

  // 23. any other error -> the detail; the row stays
  it("keeps the row and shows the detail on any other error", async () => {
    const user = userEvent.setup();
    await searchAndList(user, () =>
      jsonResponse(422, { detail: "A booking cannot start in the past." }),
    );

    await user.click(within(rowOf("Atlas")).getByRole("button"));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "A booking cannot start in the past.",
    );
    expect(resultRows()).toEqual([
      "Atlas 10 seats Book this room",
      "Boreal 12 seats Book this room",
    ]);
    expect(within(rowOf("Atlas")).getByRole("button")).toBeEnabled();
  });

  // 24. changing a search field clears the results and the messages
  it("clears the results and messages when a search field changes", async () => {
    const user = userEvent.setup();
    await searchAndList(user, () =>
      jsonResponse(409, { detail: "That room is already booked at that time." }),
    );
    await user.click(within(rowOf("Atlas")).getByRole("button"));
    await screen.findByRole("alert");

    await user.selectOptions(screen.getByLabelText("End time"), "11:30");

    expect(screen.queryByRole("alert")).not.toBeInTheDocument();
    expect(resultRows()).toEqual([]);
  });
});
