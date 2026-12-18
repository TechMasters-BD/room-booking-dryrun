import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import App from "../App.jsx";
import NameGate from "./NameGate.jsx";
import { jsonResponse, stubFetch } from "../test/fetchMock.js";

describe("NameGate", () => {
  // 31. blank -> "Please enter your name."; 101 characters -> too long; "Sam" -> onSave("Sam")
  it("refuses a blank name and keeps focus in the field", async () => {
    const user = userEvent.setup();
    const onSave = vi.fn();
    render(<NameGate onSave={onSave} />);

    expect(screen.getByRole("heading", { level: 1, name: "Who are you?" })).toBeInTheDocument();
    const field = screen.getByLabelText("Your name");
    expect(field).toHaveFocus();
    await user.type(field, "   ");
    await user.click(screen.getByRole("button", { name: "Continue" }));

    expect(screen.getByRole("alert")).toHaveTextContent("Please enter your name.");
    expect(field).toHaveAttribute("aria-invalid", "true");
    expect(field).toHaveFocus();
    expect(onSave).not.toHaveBeenCalled();
  });

  it("refuses a name longer than 100 characters", async () => {
    const user = userEvent.setup();
    const onSave = vi.fn();
    render(<NameGate onSave={onSave} />);

    await user.click(screen.getByLabelText("Your name"));
    await user.paste("x".repeat(101));
    await user.click(screen.getByRole("button", { name: "Continue" }));

    expect(screen.getByRole("alert")).toHaveTextContent(
      "Your name must be at most 100 characters.",
    );
    expect(onSave).not.toHaveBeenCalled();
  });

  it("saves the trimmed name with Enter", async () => {
    const user = userEvent.setup();
    const onSave = vi.fn();
    render(<NameGate onSave={onSave} />);

    await user.type(screen.getByLabelText("Your name"), "  Sam {Enter}");

    expect(onSave).toHaveBeenCalledWith("Sam");
    expect(screen.queryByRole("alert")).not.toBeInTheDocument();
  });

  it("is prefilled with initialName", () => {
    render(<NameGate initialName="Sam" onSave={vi.fn()} />);

    expect(screen.getByLabelText("Your name")).toHaveValue("Sam");
  });
});

// 32. no stored name: "Who are you?" before the Book page; after Continue the top bar shows
//     "Sam" and Change; Change shows the form prefilled (M1, BR5.1, BR5.2)
describe("App name gate", () => {
  beforeEach(() => {
    sessionStorage.clear();
    window.history.pushState({}, "", "/");
  });

  afterEach(() => {
    window.history.pushState({}, "", "/");
  });

  it("asks for the name before Book, then shows it in the top bar with Change", async () => {
    const user = userEvent.setup();
    const fetchMock = stubFetch({
      "GET /api/health": () => jsonResponse(200, { status: "ok" }),
      "GET /api/rooms": () => jsonResponse(200, [{ id: 1, name: "Atlas", capacity: 8 }]),
    });
    render(<App />);
    const banner = screen.getByRole("banner");
    expect(within(banner).queryByRole("button", { name: "Change" })).not.toBeInTheDocument();

    await user.click(within(banner).getByRole("link", { name: "Book" }));

    expect(screen.getByRole("heading", { level: 1, name: "Who are you?" })).toBeInTheDocument();
    expect(within(banner).getByRole("link", { name: "Book" })).toHaveAttribute(
      "aria-current",
      "page",
    );
    // The Rooms page loaded the rooms once; the Book page asks only after the name is given.
    expect(fetchMock.mock.calls.filter(([url]) => url === "/api/rooms")).toHaveLength(1);
    await user.type(screen.getByLabelText("Your name"), "Sam");
    await user.click(screen.getByRole("button", { name: "Continue" }));

    expect(
      await screen.findByRole("heading", { level: 1, name: "Book a room" }),
    ).toBeInTheDocument();
    expect(within(banner).getByText("Sam")).toBeInTheDocument();
    expect(sessionStorage.getItem("roombooker.name")).toBe("Sam");
    expect(fetchMock.mock.calls.filter(([url]) => url === "/api/rooms")).toHaveLength(2);

    await user.click(within(banner).getByRole("button", { name: "Change" }));

    expect(screen.getByRole("heading", { level: 1, name: "Who are you?" })).toBeInTheDocument();
    expect(screen.getByLabelText("Your name")).toHaveValue("Sam");
    await user.clear(screen.getByLabelText("Your name"));
    await user.type(screen.getByLabelText("Your name"), "Alex");
    await user.click(screen.getByRole("button", { name: "Continue" }));
    expect(within(banner).getByText("Alex")).toBeInTheDocument();
  });

  it("shows a stored name in the top bar without asking", async () => {
    sessionStorage.setItem("roombooker.name", "Sam");
    stubFetch({
      "GET /api/health": () => jsonResponse(200, { status: "ok" }),
      "GET /api/rooms": () => jsonResponse(200, []),
    });
    window.history.pushState({}, "", "/book");

    render(<App />);

    expect(within(screen.getByRole("banner")).getByText("Sam")).toBeInTheDocument();
    expect(screen.queryByText("Who are you?")).not.toBeInTheDocument();
    expect(await screen.findByText("There are no rooms yet.")).toBeInTheDocument();
  });
});
