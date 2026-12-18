import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";
import App from "../App.jsx";
import RoomsPage from "./RoomsPage.jsx";
import { jsonResponse, stubFetch } from "../test/fetchMock.js";

const atlas = { id: 1, name: "Atlas", capacity: 8 };
const boreal = { id: 2, name: "Boreal", capacity: 12 };

function roomRows() {
  return within(screen.getByRole("table"))
    .getAllByRole("row")
    .slice(1)
    .map((row) => within(row).getAllByRole("cell").map((cell) => cell.textContent));
}

async function fillForm(user, name, capacity) {
  await user.type(screen.getByLabelText("Name"), name);
  await user.type(screen.getByLabelText("Capacity"), capacity);
}

describe("RoomsPage", () => {
  // 25. "Loading rooms..." then the rooms with capacities (AC1.2.1)
  it('shows "Loading rooms..." then the rooms with their capacities', async () => {
    let answer;
    stubFetch({ "GET /api/rooms": () => new Promise((resolve) => (answer = resolve)) });

    render(<RoomsPage />);

    expect(screen.getByText("Loading rooms...")).toBeInTheDocument();
    answer(jsonResponse(200, [atlas, boreal]));
    expect(await screen.findByRole("table")).toBeInTheDocument();
    expect(screen.queryByText("Loading rooms...")).not.toBeInTheDocument();
    expect(roomRows()).toEqual([
      ["Atlas", "8"],
      ["Boreal", "12"],
    ]);
  });

  // 26. "No rooms yet. Add the first one below." when the list is empty (AC1.2.2)
  it("shows the empty message and the form when there are no rooms", async () => {
    stubFetch({ "GET /api/rooms": () => jsonResponse(200, []) });

    render(<RoomsPage />);

    expect(await screen.findByText("No rooms yet. Add the first one below.")).toBeInTheDocument();
    expect(screen.queryByRole("table")).not.toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Add room" })).toBeInTheDocument();
  });

  // 27. "Could not load rooms." when the list call fails (BR1.7)
  it('shows "Could not load rooms." when the list call fails', async () => {
    stubFetch({
      "GET /api/rooms": () => {
        throw new TypeError("Failed to fetch");
      },
    });

    render(<RoomsPage />);

    expect(await screen.findByRole("alert")).toHaveTextContent("Could not load rooms.");
    expect(screen.queryByText("Loading rooms...")).not.toBeInTheDocument();
  });

  // 28. adding "Atlas"/8 shows it in the table, "Room Atlas added." and clears the form (AC1.1.1)
  it("adds a room to the table, confirms it and clears the form", async () => {
    const user = userEvent.setup();
    let answer;
    const fetchMock = stubFetch({
      "GET /api/rooms": () => jsonResponse(200, [boreal]),
      "POST /api/rooms": () => new Promise((resolve) => (answer = resolve)),
    });
    render(<RoomsPage />);
    await screen.findByRole("table");

    await fillForm(user, "Atlas", "8");
    await user.click(screen.getByRole("button", { name: "Add room" }));

    expect(screen.getByRole("button", { name: "Adding..." })).toBeDisabled();
    answer(jsonResponse(201, atlas));
    expect(await screen.findByRole("status")).toHaveTextContent("Room Atlas added.");
    expect(roomRows()).toEqual([
      ["Atlas", "8"],
      ["Boreal", "12"],
    ]);
    expect(screen.getByLabelText("Name")).toHaveValue("");
    expect(screen.getByLabelText("Capacity")).toHaveValue(null);
    expect(screen.getByRole("button", { name: "Add room" })).toBeEnabled();
    const [, options] = fetchMock.mock.calls.find(([, init]) => init?.method === "POST");
    expect(JSON.parse(options.body)).toEqual({ name: "Atlas", capacity: 8 });
  });

  // 29. a 409 shows the detail text and keeps what was typed (AC1.1.2, AC1.1.4)
  it("shows the API detail on a 409 and keeps what was typed", async () => {
    const user = userEvent.setup();
    stubFetch({
      "GET /api/rooms": () => jsonResponse(200, [atlas]),
      "POST /api/rooms": () => jsonResponse(409, { detail: "A room with that name already exists." }),
    });
    render(<RoomsPage />);
    await screen.findByRole("table");

    await fillForm(user, "atlas", "4");
    await user.click(screen.getByRole("button", { name: "Add room" }));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "A room with that name already exists.",
    );
    expect(screen.getByLabelText("Name")).toHaveValue("atlas");
    expect(screen.getByLabelText("Capacity")).toHaveValue(4);
    expect(roomRows()).toEqual([["Atlas", "8"]]);
  });
});

// 30. the top bar shows "Room Booker", the Rooms link marked current, and the badge (M0)
describe("App top bar", () => {
  it('shows "Room Booker", the current Rooms link and the API badge', async () => {
    stubFetch({
      "GET /api/health": () => jsonResponse(200, { status: "ok" }),
      "GET /api/rooms": () => jsonResponse(200, []),
    });

    render(<App />);

    const banner = screen.getByRole("banner");
    expect(within(banner).getByText("Room Booker")).toBeInTheDocument();
    const roomsLink = within(banner).getByRole("link", { name: "Rooms" });
    expect(roomsLink).toHaveAttribute("aria-current", "page");
    expect(await within(banner).findByText("API connected")).toBeInTheDocument();
    expect(await screen.findByRole("heading", { level: 1, name: "Rooms" })).toBeInTheDocument();
  });
});
