import { render, screen } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it } from "vitest";
import BookPage from "./BookPage.jsx";
import MyBookingsPage from "./MyBookingsPage.jsx";
import RoomsPage from "./RoomsPage.jsx";
import { jsonResponse, stubFetch } from "../test/fetchMock.js";

const atlas = { id: 1, name: "Atlas", capacity: 8 };

// FR4.2: a grey subtitle sits directly under each page's h1.
function expectSubtitleAfterHeading(headingName, subtitleText) {
  const heading = screen.getByRole("heading", { level: 1, name: headingName });
  const subtitle = screen.getByText(subtitleText);
  expect(subtitle).toHaveClass("page-subtitle");
  expect(heading.nextElementSibling).toBe(subtitle);
}

describe("page subtitles", () => {
  beforeEach(() => {
    sessionStorage.setItem("roombooker.name", "Sam");
  });

  afterEach(() => {
    sessionStorage.clear();
  });

  it("Rooms shows its subtitle right after the heading", async () => {
    stubFetch({ "GET /api/rooms": () => jsonResponse(200, [atlas]) });
    render(<RoomsPage />);
    await screen.findByRole("table");

    expectSubtitleAfterHeading("Rooms", "Every room in the office.");
  });

  it("Book a room shows its subtitle right after the heading", async () => {
    stubFetch({ "GET /api/rooms": () => jsonResponse(200, [atlas]) });
    render(<BookPage />);
    await screen.findByLabelText("Room");

    expectSubtitleAfterHeading("Book a room", "Pick a room, a day and a time.");
  });

  it("My bookings shows its subtitle right after the heading", async () => {
    stubFetch({ "GET /api/bookings/mine": () => jsonResponse(200, []) });
    render(<MyBookingsPage />);
    await screen.findByText("You have no bookings yet.");

    expectSubtitleAfterHeading("My bookings", "The bookings you have made under your name.");
  });
});
