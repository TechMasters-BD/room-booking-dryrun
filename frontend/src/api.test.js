import { beforeEach, describe, expect, it } from "vitest";
import { cancelBooking, createBooking, getJson, listMyBookings, postJson } from "./api.js";
import { findRooms, getDay } from "./api.js";
import { saveName } from "./name.js";
import { htmlResponse, jsonResponse, stubFetch } from "./test/fetchMock.js";

// 22. getJson/postJson return the body on 2xx and throw an error carrying `detail` on 4xx/5xx;
//     a network failure throws "API not reachable" (BR1.7, FR6.5)
describe("api helper", () => {
  it("getJson returns the JSON body on 200", async () => {
    stubFetch({ "GET /api/rooms": () => jsonResponse(200, [{ id: 1, name: "Atlas", capacity: 8 }]) });

    await expect(getJson("/api/rooms")).resolves.toEqual([{ id: 1, name: "Atlas", capacity: 8 }]);
  });

  it("postJson sends the body as JSON and returns the created resource on 201", async () => {
    const fetchMock = stubFetch({
      "POST /api/rooms": () => jsonResponse(201, { id: 1, name: "Atlas", capacity: 8 }),
    });

    const room = await postJson("/api/rooms", { name: "Atlas", capacity: 8 });

    expect(room).toEqual({ id: 1, name: "Atlas", capacity: 8 });
    const [, options] = fetchMock.mock.calls[0];
    expect(options.headers["Content-Type"]).toBe("application/json");
    expect(JSON.parse(options.body)).toEqual({ name: "Atlas", capacity: 8 });
  });

  it("throws an error carrying the detail text on a 4xx", async () => {
    stubFetch({
      "POST /api/rooms": () => jsonResponse(409, { detail: "A room with that name already exists." }),
    });

    await expect(postJson("/api/rooms", { name: "atlas", capacity: 4 })).rejects.toThrow(
      "A room with that name already exists.",
    );
  });

  it("throws an error carrying the detail text on a 5xx", async () => {
    stubFetch({ "GET /api/rooms": () => jsonResponse(500, { detail: "Something went wrong." }) });

    await expect(getJson("/api/rooms")).rejects.toThrow("Something went wrong.");
  });

  it('throws "API not reachable" on a network failure', async () => {
    stubFetch({
      "GET /api/rooms": () => {
        throw new TypeError("Failed to fetch");
      },
    });

    await expect(getJson("/api/rooms")).rejects.toThrow("API not reachable");
  });

  it('throws "API not reachable" when an error answer has no detail', async () => {
    stubFetch({ "GET /api/rooms": () => htmlResponse(502) });

    await expect(getJson("/api/rooms")).rejects.toThrow("API not reachable");
  });
});

const booking = {
  id: 7,
  room_id: 1,
  room_name: "Atlas",
  user: "Sam",
  start: "2026-12-21T10:00:00",
  end: "2026-12-21T11:00:00",
};

describe("api helper with a name", () => {
  beforeEach(() => {
    sessionStorage.clear();
  });

  // 29. every getJson / postJson call sends X-User with the stored name (BR5.2)
  it("sends X-User on every call when a name is stored", async () => {
    saveName("Sam");
    const fetchMock = stubFetch({
      "GET /api/rooms": () => jsonResponse(200, []),
      "POST /api/rooms": () => jsonResponse(201, { id: 1, name: "Atlas", capacity: 8 }),
    });

    await getJson("/api/rooms");
    await postJson("/api/rooms", { name: "Atlas", capacity: 8 });

    const [[, getOptions], [, postOptions]] = fetchMock.mock.calls;
    expect(getOptions.headers["X-User"]).toBe("Sam");
    expect(postOptions.headers["X-User"]).toBe("Sam");
    expect(postOptions.headers["Content-Type"]).toBe("application/json");
  });

  it("sends no X-User when no name is stored", async () => {
    const fetchMock = stubFetch({ "GET /api/rooms": () => jsonResponse(200, []) });

    await getJson("/api/rooms");

    const [, options] = fetchMock.mock.calls[0];
    expect(options.headers?.["X-User"]).toBeUndefined();
  });

  // 30. createBooking posts to /api/bookings and returns the booking; a 409 throws the detail
  it("createBooking posts the body and returns the booking", async () => {
    saveName("Sam");
    const fetchMock = stubFetch({ "POST /api/bookings": () => jsonResponse(201, booking) });
    const body = { room_id: 1, start: "2026-12-21T10:00:00", end: "2026-12-21T11:00:00" };

    await expect(createBooking(body)).resolves.toEqual(booking);

    const [url, options] = fetchMock.mock.calls[0];
    expect(url).toBe("/api/bookings");
    expect(JSON.parse(options.body)).toEqual(body);
    expect(options.headers["X-User"]).toBe("Sam");
  });

  it("createBooking throws the API detail on a 409", async () => {
    saveName("Sam");
    stubFetch({
      "POST /api/bookings": () =>
        jsonResponse(409, { detail: "That room is already booked at that time." }),
    });

    await expect(
      createBooking({ room_id: 1, start: "2026-12-21T10:00:00", end: "2026-12-21T11:00:00" }),
    ).rejects.toThrow("That room is already booked at that time.");
  });
});

// U3: listMyBookings and cancelBooking send X-User (BR8.1, BR8.5)
describe("api helper for My bookings", () => {
  beforeEach(() => {
    sessionStorage.clear();
    saveName("Sam");
  });

  it("listMyBookings sends GET /api/bookings/mine with X-User and returns the list", async () => {
    const fetchMock = stubFetch({ "GET /api/bookings/mine": () => jsonResponse(200, [booking]) });

    await expect(listMyBookings()).resolves.toEqual([booking]);

    const [url, options] = fetchMock.mock.calls[0];
    expect(url).toBe("/api/bookings/mine");
    expect(options.method).toBe("GET");
    expect(options.headers["X-User"]).toBe("Sam");
  });

  it("cancelBooking sends DELETE /api/bookings/7 with X-User and resolves on 204", async () => {
    const fetchMock = stubFetch({ "DELETE /api/bookings/7": () => jsonResponse(204, undefined) });

    await expect(cancelBooking(7)).resolves.toBeUndefined();

    const [url, options] = fetchMock.mock.calls[0];
    expect(url).toBe("/api/bookings/7");
    expect(options.method).toBe("DELETE");
    expect(options.headers["X-User"]).toBe("Sam");
  });

  it("cancelBooking rejects with the API detail on a 409", async () => {
    stubFetch({
      "DELETE /api/bookings/7": () =>
        jsonResponse(409, { detail: "This booking has already started." }),
    });

    await expect(cancelBooking(7)).rejects.toThrow("This booking has already started.");
  });

  it('cancelBooking rejects with "API not reachable" on a network failure', async () => {
    stubFetch({
      "DELETE /api/bookings/7": () => {
        throw new TypeError("Failed to fetch");
      },
    });

    await expect(cancelBooking(7)).rejects.toThrow("API not reachable");
  });
});

// U4: getDay and findRooms (BR9, BR10); neither needs a name
describe("api helper for Day view and Find a room", () => {
  beforeEach(() => {
    sessionStorage.clear();
  });

  it("getDay sends GET /api/rooms/3/day?date=2026-12-21 and returns the slots", async () => {
    const slots = [
      { start: "2026-12-21T00:00:00", end: "2026-12-22T00:00:00", status: "free" },
    ];
    const fetchMock = stubFetch({
      "GET /api/rooms/3/day?date=2026-12-21": () => jsonResponse(200, slots),
    });

    await expect(getDay(3, "2026-12-21")).resolves.toEqual(slots);

    const [url, options] = fetchMock.mock.calls[0];
    expect(url).toBe("/api/rooms/3/day?date=2026-12-21");
    expect(options.method).toBe("GET");
  });

  it("findRooms sends GET /api/rooms/available with the values URL-encoded", async () => {
    const atlas = { id: 1, name: "Atlas", capacity: 10 };
    const url =
      "/api/rooms/available?people=8&start=2026-12-21T10%3A00%3A00&end=2026-12-21T11%3A00%3A00";
    const fetchMock = stubFetch({ [`GET ${url}`]: () => jsonResponse(200, [atlas]) });

    await expect(findRooms(8, "2026-12-21T10:00:00", "2026-12-21T11:00:00")).resolves.toEqual([
      atlas,
    ]);

    expect(fetchMock.mock.calls[0][0]).toBe(url);
  });

  it("findRooms rejects with the API detail on a 422", async () => {
    stubFetch({
      "GET /api/rooms/available?people=0&start=a&end=b": () =>
        jsonResponse(422, { detail: "People must be a whole number of at least 1." }),
    });

    await expect(findRooms(0, "a", "b")).rejects.toThrow(
      "People must be a whole number of at least 1.",
    );
  });
});
