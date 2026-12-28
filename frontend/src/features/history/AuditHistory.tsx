import { useState } from "react";
import { formatMoney } from "../../lib/format";
import {
  AUDIT_STATUSES,
  type AuditResult,
  type AuditStatus,
} from "../../types/domain";
import { STATUS_STYLES } from "../audit/statusMeta";
import { useAudits } from "./useAudits";

interface AuditHistoryProps {
  refreshKey: number;
  selectedReportId?: number | null;
  onSelectAudit: (audit: AuditResult) => void;
}

export const AuditHistory = ({
  refreshKey,
  selectedReportId,
  onSelectAudit,
}: AuditHistoryProps) => {
  const [statusFilter, setStatusFilter] = useState<AuditStatus | undefined>(
    undefined,
  );
  const { audits, isLoading, error, retry } = useAudits(
    statusFilter,
    refreshKey,
  );

  return (
    <section
      aria-label="Historial de rendiciones"
      aria-busy={isLoading}
      className="flex flex-col rounded-xl border border-slate-200 bg-white shadow-sm"
    >
      <header className="border-b border-slate-100 px-6 py-4">
        <div className="flex items-center justify-between gap-2">
          <div>
            <h2 className="text-base font-semibold text-slate-900">
              Historial de rendiciones
            </h2>
            <p className="mt-0.5 text-xs text-slate-500">
              Filtra por estado para revisar el flujo Human-in-the-Loop
            </p>
          </div>
          {!isLoading && !error && (
            <span className="rounded-full bg-slate-100 px-2.5 py-0.5 text-xs font-medium text-slate-700 tabular-nums">
              {audits.length}
            </span>
          )}
        </div>

        <fieldset className="mt-4 flex flex-wrap gap-1.5">
          <legend className="sr-only">Filtrar por estado</legend>
          <button
            type="button"
            aria-pressed={statusFilter === undefined}
            onClick={() => setStatusFilter(undefined)}
            className={`rounded-lg px-3 py-1.5 text-xs font-medium transition focus-visible:ring-2 focus-visible:ring-slate-900 focus-visible:outline-none ${
              statusFilter === undefined
                ? "bg-slate-900 text-white"
                : "bg-slate-100 text-slate-700 hover:bg-slate-200"
            }`}
          >
            Todos
          </button>

          {AUDIT_STATUSES.map((status) => {
            const isActive = statusFilter === status;
            return (
              <button
                key={status}
                type="button"
                aria-pressed={isActive}
                onClick={() => setStatusFilter(status)}
                className={`rounded-lg px-3 py-1.5 text-xs font-medium transition focus-visible:ring-2 focus-visible:ring-slate-900 focus-visible:outline-none ${
                  isActive
                    ? "bg-slate-900 text-white"
                    : "bg-slate-100 text-slate-700 hover:bg-slate-200"
                }`}
              >
                {STATUS_STYLES[status].filterLabel}
              </button>
            );
          })}
        </fieldset>
      </header>

      <div className="p-4">
        {isLoading && (
          <output className="block space-y-3">
            <span className="sr-only">
              Cargando historial de rendiciones...
            </span>
            {[0, 1, 2].map((index) => (
              <div
                key={index}
                className="h-20 animate-pulse rounded-lg border border-slate-100 bg-slate-50"
              />
            ))}
          </output>
        )}

        {!isLoading && error && (
          <div
            role="alert"
            className="rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-800"
          >
            <p className="font-medium">Error al cargar el historial</p>
            <p className="mt-1 text-xs text-red-700">{error}</p>
            <button
              type="button"
              onClick={retry}
              className="mt-3 rounded-md border border-red-300 bg-white px-3 py-1.5 text-xs font-medium text-red-800 transition hover:bg-red-100 focus-visible:ring-2 focus-visible:ring-red-600 focus-visible:outline-none"
            >
              Reintentar
            </button>
          </div>
        )}

        {!isLoading && !error && audits.length === 0 && (
          <div className="rounded-lg border border-dashed border-slate-200 px-4 py-10 text-center">
            <p className="text-sm font-medium text-slate-700">
              No hay rendiciones para este filtro
            </p>
            <p className="mt-1 text-xs text-slate-500">
              {statusFilter
                ? "Prueba seleccionando otro estado o sube un nuevo comprobante."
                : "Sube tu primer recibo para ver el historial auditado aquí."}
            </p>
          </div>
        )}

        {!isLoading && !error && audits.length > 0 && (
          <ul className="max-h-[34rem] space-y-2.5 overflow-y-auto pr-1">
            {audits.map((audit, index) => {
              const statusMeta = STATUS_STYLES[audit.status];
              const isSelected =
                selectedReportId != null &&
                audit.report_id != null &&
                selectedReportId === audit.report_id;
              const itemKey =
                audit.report_id != null
                  ? `report-${audit.report_id}`
                  : `audit-${index}`;

              return (
                <li key={itemKey}>
                  <button
                    type="button"
                    onClick={() => onSelectAudit(audit)}
                    aria-current={isSelected ? "true" : undefined}
                    className={`w-full rounded-lg border p-3.5 text-left transition focus-visible:ring-2 focus-visible:ring-slate-900 focus-visible:outline-none ${
                      isSelected
                        ? "border-slate-900 bg-slate-50 ring-1 ring-slate-900"
                        : "border-slate-200 bg-white hover:border-slate-300 hover:bg-slate-50/70"
                    }`}
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div className="flex items-center gap-2">
                        <span className="text-sm font-semibold text-slate-900 tabular-nums">
                          {audit.report_id != null
                            ? `#${audit.report_id}`
                            : "Sin ID"}
                        </span>
                        {audit.suspected_prompt_injection && (
                          <span className="rounded-md border border-red-200 bg-red-50 px-1.5 py-0.5 text-[11px] font-semibold text-red-700">
                            Prompt Injection
                          </span>
                        )}
                      </div>

                      <span
                        className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-medium ${statusMeta.badgeClass}`}
                      >
                        <span
                          aria-hidden="true"
                          className={`h-1.5 w-1.5 rounded-full ${statusMeta.dotClass}`}
                        />
                        {statusMeta.label}
                      </span>
                    </div>

                    <div className="mt-2 flex items-baseline justify-between gap-2">
                      <span className="text-sm font-semibold text-slate-900 tabular-nums">
                        {formatMoney(audit.amount_usd, "USD")}
                      </span>
                      {audit.currency && audit.currency !== "USD" && (
                        <span className="text-xs text-slate-500 tabular-nums">
                          Orig:{" "}
                          {formatMoney(audit.amount_original, audit.currency)}
                        </span>
                      )}
                    </div>

                    <p className="mt-1.5 line-clamp-2 text-xs text-slate-600">
                      {audit.reasoning}
                    </p>
                  </button>
                </li>
              );
            })}
          </ul>
        )}
      </div>
    </section>
  );
};
