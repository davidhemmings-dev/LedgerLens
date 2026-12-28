import { describe, expect, it } from "vitest";
import { MAX_FILE_SIZE_BYTES, validateReceipt } from "./validation";

describe("validateReceipt", () => {
  it("accepts valid PDF, JPEG, and PNG files within size limit", () => {
    const pdf = new File(["%PDF-1.4"], "recibo.pdf", {
      type: "application/pdf",
    });
    const jpg = new File(["img"], "recibo.jpg", { type: "image/jpeg" });
    const png = new File(["img"], "recibo.png", { type: "image/png" });

    expect(validateReceipt(pdf)).toBeNull();
    expect(validateReceipt(jpg)).toBeNull();
    expect(validateReceipt(png)).toBeNull();
  });

  it("rejects empty files", () => {
    const empty = new File([], "empty.pdf", { type: "application/pdf" });
    expect(validateReceipt(empty)).toMatch(/vacío/i);
  });

  it("rejects files with empty or unsupported MIME types", () => {
    const noMime = new File(["abc"], "mystery", { type: "" });
    const txt = new File(["abc"], "notes.txt", { type: "text/plain" });

    expect(validateReceipt(noMime)).toMatch(/no soportado/i);
    expect(validateReceipt(txt)).toMatch(/no soportado/i);
  });

  it("rejects files larger than 10 MB", () => {
    const bigFile = new File(["x"], "huge.pdf", { type: "application/pdf" });
    Object.defineProperty(bigFile, "size", {
      value: MAX_FILE_SIZE_BYTES + 1,
    });

    expect(validateReceipt(bigFile)).toMatch(/10 MB/i);
  });
});
