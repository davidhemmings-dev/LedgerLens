import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { ApiError, uploadAudit } from "../../lib/api";
import type { AuditResult } from "../../types/domain";
import { ReceiptUpload } from "./ReceiptUpload";

vi.mock("../../lib/api", async (importOriginal) => {
  const actual = await importOriginal<typeof import("../../lib/api")>();
  return {
    ...actual,
    uploadAudit: vi.fn(),
  };
});

describe("ReceiptUpload", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("blocks invalid file types on the client without calling the API", () => {
    const onAuditComplete = vi.fn();
    render(<ReceiptUpload onAuditComplete={onAuditComplete} />);

    const input = screen.getByLabelText(/seleccionar archivo/i);
    const badFile = new File(["hello"], "malicioso.exe", {
      type: "application/x-msdownload",
    });

    fireEvent.change(input, { target: { files: [badFile] } });

    expect(screen.getByRole("alert")).toHaveTextContent(/no soportado/i);
    expect(uploadAudit).not.toHaveBeenCalled();
    expect(onAuditComplete).not.toHaveBeenCalled();
  });

  it("uploads a valid receipt and notifies parent with the AuditResult", async () => {
    const mockResult: AuditResult = {
      report_id: 42,
      status: "approved",
      amount_original: "18.50",
      currency: "USD",
      amount_usd: "18.50",
      policy_citation: "Sección 3.1: Almuerzos hasta 25 USD.",
      suspected_prompt_injection: false,
      reasoning: "Gasto dentro del límite.",
    };
    vi.mocked(uploadAudit).mockResolvedValueOnce(mockResult);

    const onAuditComplete = vi.fn();
    render(<ReceiptUpload onAuditComplete={onAuditComplete} />);

    const input = screen.getByLabelText(/seleccionar archivo/i);
    const validFile = new File(["%PDF"], "almuerzo.pdf", {
      type: "application/pdf",
    });

    fireEvent.change(input, { target: { files: [validFile] } });

    await waitFor(() => {
      expect(onAuditComplete).toHaveBeenCalledWith(mockResult);
    });
    expect(uploadAudit).toHaveBeenCalledTimes(1);
  });

  it("renders a friendly alert when the backend responds with 502", async () => {
    vi.mocked(uploadAudit).mockRejectedValueOnce(
      new ApiError(502, "Gemini upstream timeout"),
    );

    render(<ReceiptUpload onAuditComplete={vi.fn()} />);

    const input = screen.getByLabelText(/seleccionar archivo/i);
    const validFile = new File(["%PDF"], "almuerzo.pdf", {
      type: "application/pdf",
    });

    fireEvent.change(input, { target: { files: [validFile] } });

    const alert = await screen.findByRole("alert");
    expect(alert).toHaveTextContent(/error temporal al procesar/i);
  });
});
