import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { fetchAudits } from "../../lib/api";
import type { AuditResult } from "../../types/domain";
import { AuditHistory } from "./AuditHistory";

vi.mock("../../lib/api", async (importOriginal) => {
  const actual = await importOriginal<typeof import("../../lib/api")>();
  return {
    ...actual,
    fetchAudits: vi.fn(),
  };
});

const SAMPLE_AUDITS: AuditResult[] = [
  {
    report_id: 10,
    status: "approved",
    amount_original: "15.00",
    currency: "USD",
    amount_usd: "15.00",
    policy_citation: "Política §1",
    suspected_prompt_injection: false,
    reasoning: "Taxi aeropuerto aprobado.",
  },
  {
    report_id: 11,
    status: "pending_human_review",
    amount_original: "500.00",
    currency: "USD",
    amount_usd: "500.00",
    policy_citation: null,
    suspected_prompt_injection: true,
    reasoning: "Intento de inyección detectado en factura.",
  },
];

describe("AuditHistory", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("loads audits, allows selecting a row, and refetches when filtering by status", async () => {
    const user = userEvent.setup();
    const onSelectAudit = vi.fn();

    vi.mocked(fetchAudits)
      .mockResolvedValueOnce(SAMPLE_AUDITS)
      .mockResolvedValueOnce([SAMPLE_AUDITS[1]!]);

    render(
      <AuditHistory
        refreshKey={0}
        selectedReportId={null}
        onSelectAudit={onSelectAudit}
      />,
    );

    expect(await screen.findByText("#10")).toBeInTheDocument();
    expect(screen.getByText("#11")).toBeInTheDocument();
    expect(screen.getByText("Prompt Injection")).toBeInTheDocument();

    await user.click(screen.getByRole("button", { name: /#10/i }));
    expect(onSelectAudit).toHaveBeenCalledWith(SAMPLE_AUDITS[0]);

    await user.click(screen.getByRole("button", { name: "Revisión humana" }));

    await waitFor(() => {
      expect(fetchAudits).toHaveBeenLastCalledWith(
        "pending_human_review",
        expect.any(AbortSignal),
      );
    });
  });

  it("shows an empty state when there are no audits", async () => {
    vi.mocked(fetchAudits).mockResolvedValueOnce([]);

    render(
      <AuditHistory
        refreshKey={0}
        selectedReportId={null}
        onSelectAudit={vi.fn()}
      />,
    );

    expect(
      await screen.findByText(/No hay rendiciones para este filtro/i),
    ).toBeInTheDocument();
  });
});
