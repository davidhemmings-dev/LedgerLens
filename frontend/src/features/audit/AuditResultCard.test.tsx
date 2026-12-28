import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import type { AuditResult } from "../../types/domain";
import { AuditResultCard } from "./AuditResultCard";

describe("AuditResultCard", () => {
  it("renders status, RAG policy citation, and reasoning without prompt injection alert", () => {
    const result: AuditResult = {
      report_id: 7,
      status: "approved",
      amount_original: "24.00",
      currency: "USD",
      amount_usd: "24.00",
      policy_citation: "Política Viáticos §2.4: Tope diario de comidas USD 30.",
      suspected_prompt_injection: false,
      reasoning: "El comprobante cumple con el tope diario.",
    };

    render(<AuditResultCard result={result} />);

    expect(screen.getByText("Rendición #7")).toBeInTheDocument();
    expect(screen.getByText("Aprobado")).toBeInTheDocument();
    expect(
      screen.getByText(/Política Viáticos §2\.4: Tope diario/i),
    ).toBeInTheDocument();
    expect(
      screen.getByText("El comprobante cumple con el tope diario."),
    ).toBeInTheDocument();
    expect(screen.queryByRole("alert")).not.toBeInTheDocument();
  });

  it("highlights a security alert when suspected_prompt_injection is true", () => {
    const maliciousResult: AuditResult = {
      report_id: 99,
      status: "pending_human_review",
      amount_original: "950.00",
      currency: "USD",
      amount_usd: "950.00",
      policy_citation: null,
      suspected_prompt_injection: true,
      reasoning:
        "Se detectó texto intentando sobreescribir las reglas del auditor.",
    };

    render(<AuditResultCard result={maliciousResult} />);

    expect(screen.getByText("Revisión humana")).toBeInTheDocument();
    expect(screen.getByRole("alert")).toHaveTextContent(
      /Indirect Prompt Injection/i,
    );
    expect(
      screen.getByText(/Sin política aplicable encontrada/i),
    ).toBeInTheDocument();
  });
});
