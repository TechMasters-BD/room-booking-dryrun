import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import ApiBadge from "./ApiBadge.jsx";
import { jsonResponse, stubFetch } from "../test/fetchMock.js";

describe("ApiBadge", () => {
  // 23. "Checking API", then "API connected" when health answers 200 {"status": "ok"} (AC5.1.2)
  it('shows "Checking API", then "API connected"', async () => {
    let answer;
    const fetchMock = stubFetch({
      "GET /api/health": () => new Promise((resolve) => (answer = resolve)),
    });

    render(<ApiBadge />);

    expect(screen.getByRole("status")).toHaveTextContent("Checking API");
    answer(jsonResponse(200, { status: "ok" }));
    expect(await screen.findByText("API connected")).toBeInTheDocument();
    expect(screen.getByRole("status")).toHaveTextContent("API connected");
    expect(fetchMock).toHaveBeenCalledTimes(1);
  });

  // 24. "API not reachable" on network failure and on a 500 (AC5.1.3); role="status"
  it('shows "API not reachable" on a network failure', async () => {
    stubFetch({
      "GET /api/health": () => {
        throw new TypeError("Failed to fetch");
      },
    });

    render(<ApiBadge />);

    expect(await screen.findByText("API not reachable")).toBeInTheDocument();
    expect(screen.getByRole("status")).toHaveTextContent("API not reachable");
  });

  it('shows "API not reachable" on a 500', async () => {
    stubFetch({ "GET /api/health": () => jsonResponse(500, { detail: "Something went wrong." }) });

    render(<ApiBadge />);

    expect(await screen.findByText("API not reachable")).toBeInTheDocument();
    expect(screen.queryByText("API connected")).not.toBeInTheDocument();
  });

  it('shows "API not reachable" when a 200 does not say status ok', async () => {
    stubFetch({ "GET /api/health": () => jsonResponse(200, { status: "starting" }) });

    render(<ApiBadge />);

    expect(await screen.findByText("API not reachable")).toBeInTheDocument();
  });
});
