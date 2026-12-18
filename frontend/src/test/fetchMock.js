import { vi } from "vitest";

// A stand-in for the parts of a fetch Response that src/api.js reads.
export function jsonResponse(status, body) {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: async () => body,
  };
}

// A response whose body is not JSON (for example an HTML error page from a proxy).
export function htmlResponse(status) {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: async () => {
      throw new SyntaxError("Unexpected token '<'");
    },
  };
}

// Replace global fetch. `routes` maps "METHOD /path" to a function returning a response
// (or a promise of one); a route that throws or rejects acts like a network failure.
export function stubFetch(routes) {
  const fetchMock = vi.fn(async (url, options = {}) => {
    const key = `${options.method ?? "GET"} ${url}`;
    const route = routes[key];
    if (!route) {
      throw new TypeError(`No stubbed route for ${key}`);
    }
    return route(options);
  });
  vi.stubGlobal("fetch", fetchMock);
  return fetchMock;
}
