// @vitest-environment node
// Reads the stylesheet as text; Node's URL is needed for readFileSync (jsdom's URL is not).
import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";

const INTER_IMPORT =
  '@import url("https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap");';

const source = readFileSync(new URL("./styles.css", import.meta.url), "utf8");
// Comments are not statements: drop them before reading the rules.
const css = source.replace(/\/\*[\s\S]*?\*\//g, "").trim();

// Every innermost rule as { selectors, body }. Rules inside @media are included too.
function rules() {
  const found = [];
  const pattern = /([^{}]+)\{([^{}]*)\}/g;
  let match;
  while ((match = pattern.exec(css)) !== null) {
    found.push({
      selectors: match[1]
        .split(",")
        .map((selector) => selector.trim().replace(/\s+/g, " ")),
      body: match[2],
    });
  }
  return found;
}

// The declarations of every rule whose selector list contains `selector`, joined.
function declarationsFor(selector) {
  return rules()
    .filter((rule) => rule.selectors.includes(selector))
    .map((rule) => rule.body)
    .join(";");
}

function declaration(body, property) {
  const match = body.match(new RegExp(`(?:^|;|\\s)${property}\\s*:\\s*([^;]+)`));
  return match ? match[1].trim() : null;
}

describe("styles.css", () => {
  // FR2.1: Inter from Google Fonts, loaded before anything else
  it("starts with the Inter @import from Google Fonts", () => {
    expect(css.startsWith(INTER_IMPORT)).toBe(true);
  });

  // FR2.2, NFR5: Inter first, then the system font
  it("uses an Inter-first font stack that falls back to the system font", () => {
    const family = declaration(declarationsFor(":root"), "font-family");
    expect(family).not.toBeNull();
    const fonts = family.split(",").map((font) => font.trim());
    expect(fonts[0]).toBe('"Inter"');
    expect(fonts).toContain("system-ui");
    expect(fonts.indexOf("system-ui")).toBeLessThan(fonts.indexOf("sans-serif"));
    expect(fonts.at(-1)).toBe("sans-serif");
  });

  // FR1.1: the mockup palette as named custom properties
  it("defines the mockup palette as custom properties in :root", () => {
    const root = declarationsFor(":root");
    const palette = {
      "--page": "#f7f7f5",
      "--card": "#ffffff",
      "--border": "#e4e4e0",
      "--text": "#1a1a1a",
      "--muted": "#5f6368",
      "--accent": "#2f4ad0",
      "--accent-tint": "#eef1fc",
      "--error": "#b3261e",
      "--error-bg": "#fceeee",
      "--success": "#1e6b3a",
      "--success-bg": "#eaf5ee",
    };
    for (const [name, value] of Object.entries(palette)) {
      expect(declaration(root, name)?.toLowerCase(), name).toBe(value);
    }
  });

  // FR3.3: the current page's pill has the accent tint
  it("gives the current navigation link the accent tint", () => {
    const current = declarationsFor('.top-nav-link[aria-current="page"]');
    expect(declaration(current, "background")).toBe("var(--accent-tint)");
  });

  // FR6.1: both tables are white rounded cards from one shared rule
  it("styles the Rooms and My bookings tables as one card rule", () => {
    const shared = rules().find(
      (rule) => rule.selectors.includes(".room-table") && rule.selectors.includes(".booking-table"),
    );
    expect(shared).toBeDefined();
    expect(declaration(shared.body, "border-radius")).toBe("12px");
    expect(declaration(shared.body, "background")).toBe("var(--card)");
  });

  // FR7.1: error and success messages are tinted boxes
  it("gives error and success messages their tinted backgrounds", () => {
    expect(declaration(declarationsFor(".message-error"), "background")).toBe("var(--error-bg)");
    expect(declaration(declarationsFor(".message-success"), "background")).toBe(
      "var(--success-bg)",
    );
  });

  // FR9.1, NFR3: the narrow-screen breakpoint, one @import only, no !important
  it("keeps the 767px breakpoint, a single @import and no !important", () => {
    expect(css).toContain("@media (max-width: 767px)");
    expect(css.match(/@import/g)).toHaveLength(1);
    expect(css).not.toContain("!important");
  });
});
