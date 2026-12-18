import { beforeEach, describe, expect, it } from "vitest";
import { loadName, saveName } from "./name.js";

// 28. saveName trims and stores in sessionStorage under roombooker.name; loadName returns it;
//     nothing goes to localStorage (BR5.1, S2.7)
describe("name store", () => {
  beforeEach(() => {
    sessionStorage.clear();
    localStorage.clear();
  });

  it("stores the trimmed name for this browser session only", () => {
    saveName("  Sam ");

    expect(sessionStorage.getItem("roombooker.name")).toBe("Sam");
    expect(loadName()).toBe("Sam");
    expect(localStorage.length).toBe(0);
  });

  it('loadName returns "" when no name is stored', () => {
    expect(loadName()).toBe("");
  });
});
