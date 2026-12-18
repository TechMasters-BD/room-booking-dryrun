import { describe, expect, it } from "vitest";
import { QUARTER_HOURS, bookedMessage, nextQuarterHour, shownTime } from "./times.js";

// The time helpers the Book and Find pages share (moved from BookingForm, no change).
describe("times", () => {
  it("shownTime turns an API time into YYYY-MM-DD HH:MM", () => {
    expect(shownTime("2026-12-21T10:00:00")).toBe("2026-12-21 10:00");
    expect(shownTime("2026-12-22T00:00:00")).toBe("2026-12-22 00:00");
  });

  it("bookedMessage shows the end date only when it differs from the start date", () => {
    const sameDay = {
      room_name: "Atlas",
      start: "2026-12-21T10:00:00",
      end: "2026-12-21T11:00:00",
    };
    const pastMidnight = {
      room_name: "Cove",
      start: "2026-12-21T23:30:00",
      end: "2026-12-22T00:30:00",
    };

    expect(bookedMessage(sameDay)).toBe("Booked Atlas, 2026-12-21 10:00 to 11:00.");
    expect(bookedMessage(pastMidnight)).toBe(
      "Booked Cove, 2026-12-21 23:30 to 2026-12-22 00:30.",
    );
  });

  it("nextQuarterHour gives the first quarter hour after now", () => {
    expect(nextQuarterHour(new Date(2026, 11, 21, 9, 50, 30))).toEqual(
      new Date(2026, 11, 21, 10, 0),
    );
    expect(nextQuarterHour(new Date(2026, 11, 21, 10, 0))).toEqual(
      new Date(2026, 11, 21, 10, 15),
    );
    expect(nextQuarterHour(new Date(2026, 11, 21, 23, 50))).toEqual(new Date(2026, 11, 22, 0, 0));
  });

  it("offers the 96 quarter hours of a day", () => {
    expect(QUARTER_HOURS).toHaveLength(96);
    expect(QUARTER_HOURS[0]).toBe("00:00");
    expect(QUARTER_HOURS[95]).toBe("23:45");
  });
});
