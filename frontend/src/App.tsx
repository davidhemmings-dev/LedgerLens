import { useEffect, useState } from "react";
import { AuditResultCard } from "./features/audit/AuditResultCard";
import { AuditHistory } from "./features/history/AuditHistory";
import { ReceiptUpload } from "./features/upload/ReceiptUpload";
import { getHealth, isAbortError } from "./lib/api";
import type { AuditResult } from "./types/domain";

type HealthState =
  | { state: "checking" }
  | { state: "online"; environment: string }
  | { state: "offline" };

function App() {
  const [selectedAudit, setSelectedAudit] = useState<AuditResult | null>(null);
  const [refreshKey, setRefreshKey] = useState(0);
  const [health, setHealth] = useState<HealthState>({ state: "checking" });

  useEffect(() => {
    const controller = new AbortController();

    getHealth(controller.signal)
      .then((data) => {
        if (!controller.signal.aborted) {
          setHealth({
            state: "online",
            environment: data["environment"] ?? "local",
          });
        }
      })
      .catch((err) => {
        if (isAbortError(err)) {
          return;
        }
        if (!controller.signal.aborted) {
          setHealth({ state: "offline" });
        }
      });

    return () => {
      controller.abort();
    };
  }, []);

  const handleAuditComplete = (result: AuditResult) => {
    setSelectedAudit(result);
    setRefreshKey((prev) => prev + 1);
  };

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-4 px-4 py-4 sm:px-6">
          <div>
            <div className="flex items-center gap-2.5">
              <span className="inline-flex h-8 w-8 items-center justify-center rounded-lg bg-slate-900 text-sm font-bold text-white">
                LL
              </span>
              <h1 className="text-xl font-bold tracking-tight text-slate-900">
                LedgerLens
              </h1>
            </div>
            <p className="mt-1 text-xs text-slate-600 sm:text-sm">
              Auditor multimodal de gastos con citas exactas vía RAG y defensa
              contra Indirect Prompt Injection
            </p>
          </div>

          <output className="inline-flex items-center gap-2 rounded-full border border-slate-200 bg-slate-50 px-3 py-1 text-xs font-medium text-slate-700">
            <span
              aria-hidden="true"
              className={`h-2 w-2 rounded-full ${
                health.state === "online"
                  ? "bg-emerald-500"
                  : health.state === "offline"
                    ? "bg-red-500"
                    : "animate-pulse bg-amber-400"
              }`}
            />
            {health.state === "online" && `API activa · ${health.environment}`}
            {health.state === "offline" && "API sin conexión"}
            {health.state === "checking" && "Verificando API..."}
          </output>
        </div>
      </header>

      <main className="mx-auto grid max-w-6xl grid-cols-1 gap-6 px-4 py-8 sm:px-6 lg:grid-cols-12">
        <div className="space-y-6 lg:col-span-7">
          <ReceiptUpload onAuditComplete={handleAuditComplete} />

          {selectedAudit ? (
            <AuditResultCard result={selectedAudit} />
          ) : (
            <section
              aria-label="Sin veredicto seleccionado"
              className="rounded-xl border border-dashed border-slate-300 bg-white/60 px-6 py-10 text-center"
            >
              <p className="text-sm font-medium text-slate-700">
                Ningún veredicto seleccionado todavía
              </p>
              <p className="mt-1 text-xs text-slate-500">
                Sube un recibo arriba o selecciona una rendición del historial
                para inspeccionar su monto en USD, la cita exacta de la política
                RAG y el análisis de seguridad.
              </p>
            </section>
          )}
        </div>

        <aside className="lg:col-span-5">
          <AuditHistory
            refreshKey={refreshKey}
            selectedReportId={selectedAudit?.report_id}
            onSelectAudit={setSelectedAudit}
          />
        </aside>
      </main>
    </div>
  );
}

export default App;
