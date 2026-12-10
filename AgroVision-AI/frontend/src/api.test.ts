import { describe, it, expect } from "vitest";
import { label, percent } from "./api";
describe("model result presentation", () => {
  it("does not turn missing confidence into a score", () => {
    expect(percent(null)).toBe("—");
    expect(percent(0)).toBe("0.0%");
  });
  it("preserves meaningful model condition names", () => {
    expect(label("lychee Fungal_Leaf_Spot")).toBe("Fungal Leaf Spot");
  });
});
