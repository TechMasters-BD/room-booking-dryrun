import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it } from "vitest";
import App from "../App.jsx";
import FindPage from "./FindPage.jsx";
import { jsonResponse, stubFetch } from "../test/fetchMock.js";

describe("FindPage", () => {
  afterEach(() => {
    sessionStorage.clear();
  });

  it('shows the "Find a room" heading and the search form', () => {
    sessionStorage.setItem("roombooker.name", "Sam");
    stubFetch({});

    render(<FindPage />);

    expect(screen.getByRole("heading", { level: 1, name: "Find a room" })).toBeInTheDocument();
    expect(screen.getByLabelText("People")).toHaveAttribute("min", "1");
    expect(screen.getByRole("button", { name: "Find" })).toBeInTheDocument();
  });
});

// 21. Find a room with no stored name shows the name form first (Q3 = A);
// 25. the top bar marks Find as the current page
describe("App on /find", () => {
  beforeEach(() => {
    sessionStorage.clear();
    window.history.pushState({}, "", "/find");
  });

  afterEach(() => {
    window.history.pushState({}, "", "/");
    sessionStorage.clear();
  });

  it("asks for the name first, then shows Find a room", async () => {
    const user = userEvent.setup();
    const fetchMock = stubFetch({
      "GET /api/health": () => jsonResponse(200, { status: "ok" }),
    });

    render(<App />);

    expect(screen.getByRole("heading", { level: 1, name: "Who are you?" })).toBeInTheDocument();
    expect(screen.queryByLabelText("People")).not.toBeInTheDocument();
    const nav = within(screen.getByRole("banner"));
    expect(nav.getByRole("link", { name: "Find" })).toHaveAttribute("aria-current", "page");
    expect(nav.getByRole("link", { name: "Day" })).not.toHaveAttribute("aria-current");

    await user.type(screen.getByLabelText("Your name"), "Sam");
    await user.click(screen.getByRole("button", { name: "Continue" }));

    expect(
      await screen.findByRole("heading", { level: 1, name: "Find a room" }),
    ).toBeInTheDocument();
    expect(fetchMock.mock.calls.filter(([url]) => url.includes("/available"))).toHaveLength(0);
  });
});
