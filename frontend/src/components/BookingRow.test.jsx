import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import BookingRow from "./BookingRow.jsx";

const booking = {
  id: 7,
  room_id: 1,
  room_name: "Atlas",
  user: "Sam",
  start: "2026-12-22T10:00:00",
  end: "2026-12-22T11:30:00",
};

function renderRow(props) {
  const handlers = { onCancel: vi.fn(), onKeep: vi.fn(), onConfirm: vi.fn() };
  render(
    <table>
      <tbody>
        <BookingRow booking={booking} {...handlers} {...props} />
      </tbody>
    </table>,
  );
  return handlers;
}

function cells() {
  return within(screen.getByRole("row"))
    .getAllByRole("cell")
    .map((cell) => cell.textContent);
}

describe("BookingRow", () => {
  // 20/22. room, start and end as YYYY-MM-DD HH:MM; an upcoming row has Cancel (BR8.2, BR8.3)
  it("shows room, start and end with a Cancel button on an upcoming booking", async () => {
    const user = userEvent.setup();
    const { onCancel } = renderRow({ inProgress: false });

    expect(cells().slice(0, 3)).toEqual(["Atlas", "2026-12-22 10:00", "2026-12-22 11:30"]);
    const cancel = screen.getByRole("button", { name: "Cancel booking: Atlas, 2026-12-22 10:00" });
    await user.click(cancel);
    expect(onCancel).toHaveBeenCalledWith(7);
  });

  // 22. an in-progress row shows "In progress" and no Cancel (BR8.3)
  it('shows "In progress" and no Cancel on a booking that has started', () => {
    renderRow({ inProgress: true });

    expect(screen.getByText("In progress")).toBeInTheDocument();
    expect(screen.queryByRole("button")).not.toBeInTheDocument();
  });

  // 23. confirming: "Cancel this booking?" with "Yes, cancel" and "No"; focus on No (BR8.4)
  it('asks "Cancel this booking?" with Yes, cancel and No, focusing No', async () => {
    const user = userEvent.setup();
    const { onKeep, onConfirm } = renderRow({ inProgress: false, confirming: true });

    expect(screen.getByText("Cancel this booking?")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "No" })).toHaveFocus();
    await user.click(screen.getByRole("button", { name: "Yes, cancel" }));
    expect(onConfirm).toHaveBeenCalledWith(7);
    await user.click(screen.getByRole("button", { name: "No" }));
    expect(onKeep).toHaveBeenCalledTimes(1);
    await user.keyboard("{Escape}");
    expect(onKeep).toHaveBeenCalledTimes(2);
  });

  it('shows "Cancelling..." on a disabled Yes while the cancel is sent', () => {
    renderRow({ inProgress: false, confirming: true, cancelling: true });

    expect(screen.getByRole("button", { name: "Cancelling..." })).toBeDisabled();
    expect(screen.getByRole("button", { name: "No" })).toBeDisabled();
  });

  // 25. an error is shown next to the row (BR8.5)
  it("shows an error next to the row", () => {
    renderRow({ inProgress: false, error: "You can only cancel your own bookings." });

    expect(within(screen.getByRole("row")).getByRole("alert")).toHaveTextContent(
      "You can only cancel your own bookings.",
    );
    expect(screen.getByRole("button", { name: /Cancel booking/ })).toBeInTheDocument();
  });
});
