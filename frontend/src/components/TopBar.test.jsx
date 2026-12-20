import { render, screen, within } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import TopBar from "./TopBar.jsx";
import { jsonResponse, stubFetch } from "../test/fetchMock.js";

function renderTopBar(props = {}) {
  stubFetch({ "GET /api/health": () => jsonResponse(200, { status: "ok" }) });
  render(<TopBar currentPage="book" onNavigate={() => {}} {...props} />);
  return screen.getByRole("banner");
}

describe("TopBar", () => {
  // FR3.4: the mockup's order Book, Rooms, My bookings, then Day and Find
  it("lists the Main navigation links as Book, Rooms, My bookings, Day, Find", async () => {
    renderTopBar();

    const links = within(screen.getByRole("navigation", { name: "Main" })).getAllByRole("link");
    expect(links.map((link) => link.textContent)).toEqual([
      "Book",
      "Rooms",
      "My bookings",
      "Day",
      "Find",
    ]);
    expect(links.map((link) => link.getAttribute("href"))).toEqual([
      "/book",
      "/",
      "/my-bookings",
      "/day",
      "/find",
    ]);
    await screen.findByText("API connected");
  });

  // FR3.6: "Booking as" sits before the name, and only when there is a name
  it('shows "Booking as" before the name and Change, and hides it without a name', async () => {
    const banner = renderTopBar({ name: "Ana", onChangeName: () => {} });

    const label = within(banner).getByText("Booking as");
    const name = within(banner).getByText("Ana");
    const change = within(banner).getByRole("button", { name: "Change" });
    expect(label.compareDocumentPosition(name) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(name.compareDocumentPosition(change) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    await screen.findByText("API connected");

    // Edge case: with no stored name there is no label and no Change button.
    const { container } = render(<TopBar currentPage="book" onNavigate={() => {}} name="" />);
    const emptyBanner = within(container).getByRole("banner");
    expect(within(emptyBanner).queryByText("Booking as")).not.toBeInTheDocument();
    expect(within(emptyBanner).queryByRole("button", { name: "Change" })).not.toBeInTheDocument();
    await within(emptyBanner).findByText("API connected");
  });

  // FR3.2: a decorative calendar icon next to the unchanged brand text
  it('shows a decorative icon next to the brand "Room Booker"', async () => {
    const banner = renderTopBar();

    const icon = banner.querySelector("svg");
    expect(icon).not.toBeNull();
    expect(icon).toHaveAttribute("aria-hidden", "true");
    expect(within(banner).getByText("Room Booker")).toHaveTextContent(/^Room Booker$/);
    await screen.findByText("API connected");
  });
});
