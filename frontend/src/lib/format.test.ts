import { describe, expect, it } from "vitest";
import { formatMoney } from "./format";

describe("formatMoney", () => {
  it("returns an em dash for null, undefined, or empty amounts", () => {
    expect(formatMoney(null, "USD")).toBe("—");
    expect(formatMoney(undefined, "USD")).toBe("—");
    expect(formatMoney("   ", "USD")).toBe("—");
  });

  it("formats valid Decimal strings without throwing", () => {
    const formatted = formatMoney("18.50", "USD");
    expect(formatted).toContain("18,50");
  });

  it("falls back safely when currency code is unsupported or missing", () => {
    expect(formatMoney("120.00", "INVALID_CODE")).toBe("120.00 INVALID_CODE");
    expect(formatMoney("120.00", null)).toBe("120.00");
  });
});
