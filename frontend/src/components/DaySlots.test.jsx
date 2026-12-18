import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import DaySlots from "./DaySlots.jsx";

function slot(start, end, status) {
  return { start, end, status };
}

function rowTexts() {
  return screen.getAllByRole("listitem").map((item) => item.textContent.replace(/\s+/g, " "));
}

// 19. one row per slot, "HH:MM - HH:MM" and "Free" or "Booked" in words; the day end is 24:00
describe("DaySlots", () => {
  it('lists each slot as "HH:MM - HH:MM Free/Booked" with the day end as 24:00', () => {
    render(
      <DaySlots
        slots={[
          slot("2026-12-21T00:00:00", "2026-12-21T10:00:00", "free"),
          slot("2026-12-21T10:00:00", "2026-12-21T11:00:00", "booked"),
          slot("2026-12-21T11:00:00", "2026-12-21T12:00:00", "booked"),
          slot("2026-12-21T12:00:00", "2026-12-22T00:00:00", "free"),
        ]}
      />,
    );

    expect(rowTexts()).toEqual([
      "00:00 - 10:00 Free",
      "10:00 - 11:00 Booked",
      "11:00 - 12:00 Booked",
      "12:00 - 24:00 Free",
    ]);
  });

  it("writes a booked slot up to the day end as 24:00", () => {
    render(
      <DaySlots
        slots={[
          slot("2026-12-21T00:00:00", "2026-12-21T00:30:00", "booked"),
          slot("2026-12-21T00:30:00", "2026-12-21T23:00:00", "free"),
          slot("2026-12-21T23:00:00", "2026-12-22T00:00:00", "booked"),
        ]}
      />,
    );

    expect(rowTexts()).toEqual([
      "00:00 - 00:30 Booked",
      "00:30 - 23:00 Free",
      "23:00 - 24:00 Booked",
    ]);
  });

  // 20. a single free slot -> "Free all day (00:00 - 24:00)"
  it('shows "Free all day (00:00 - 24:00)" for a day with no booking', () => {
    render(<DaySlots slots={[slot("2026-12-21T00:00:00", "2026-12-22T00:00:00", "free")]} />);

    expect(screen.getByText("Free all day (00:00 - 24:00)")).toBeInTheDocument();
    expect(screen.queryByRole("listitem")).not.toBeInTheDocument();
  });
});
