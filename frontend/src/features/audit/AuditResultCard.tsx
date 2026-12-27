import { formatMoney } from "../../lib/format";
import type { AuditResult, AuditStatus } from "../../types/domain";

interface AuditResultCardProps {
  result: AuditResult;
}

interface StatusStyle {
  label: string;
  badgeClass: string;
  dotClass: string;
}

const STATUS_STYLES: Record<AuditStatus, StatusStyle> = {
  approved: {
    label: "Aprobado",
    badgeClass: "border-emerald-200 bg-emerald-50 text-emerald-800",
    dotClass: "bg-emerald-500",
  },
  pending_human_review: {
    label: "Revisión humana",
    badgeClass: "border-amber-200 bg-amber-50 text-amber-800",
    dotClass: "bg-amber-500",
  },
  rejected: {
    label: "Rechazado",
    badgeClass: "border-red-200 bg-red-50 text-red-800",
    dotClass: "bg-red-500",
  },
};

export const AuditResultCard = ({ result }: AuditResultCardProps) => {
  const statusMeta = STATUS_STYLES[result.status];

  return (
    <article
      aria-label={`Resultado de auditoría${result.report_id != null ? ` #${result.report_id}` : ""}`}
      className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm"
    >
      <header className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 px-6 py-4">
        <div>
          <p className="text-xs font-medium tracking-wide text-slate-500 uppercase">
            Veredicto de auditoría
          </p>
          <h2 className="text-lg font-semibold text-slate-900">
            {result.report_id != null
              ? `Rendición #${result.report_id}`
              : "Nueva rendición"}
          </h2>
        </div>

        <span
          className={`inline-flex items-center gap-2 rounded-full border px-3 py-1 text-sm font-medium ${statusMeta.badgeClass}`}
        >
          <span
            aria-hidden="true"
            className={`h-2 w-2 rounded-full ${statusMeta.dotClass}`}
          />
          {statusMeta.label}
        </span>
      </header>

      <div className="space-y-5 p-6">
        {result.suspected_prompt_injection && (
          <div
            role="alert"
            className="flex items-start gap-3 rounded-lg border border-red-300 bg-red-50 px-4 py-3 text-red-900"
          >
            <svg
              aria-hidden="true"
              className="mt-0.5 h-5 w-5 shrink-0 text-red-600"
              viewBox="0 0 20 20"
              fill="currentColor"
            >
              <path
                fillRule="evenodd"
                d="M8.485 2.495c.673-1.167 2.357-1.167 3.03 0l6.28 10.875c.673 1.167-.17 2.625-1.516 2.625H3.72c-1.347 0-2.189-1.458-1.515-2.625L8.485 2.495ZM10 5a.75.75 0 0 1 .75.75v3.5a.75.75 0 0 1-1.5 0v-3.5A.75.75 0 0 1 10 5Zm0 9a1 1 0 1 0 0-2 1 1 0 0 0 0 2Z"
                clipRule="evenodd"
              />
            </svg>
            <div className="text-sm">
              <p className="font-semibold">
                Posible intento de Indirect Prompt Injection
              </p>
              <p className="mt-0.5 text-red-800">
                El comprobante contiene instrucciones sospechosas. La aprobación
                automática fue bloqueada y requiere revisión humana.
              </p>
            </div>
          </div>
        )}

        <dl className="grid grid-cols-1 gap-4 rounded-lg bg-slate-50 p-4 sm:grid-cols-2">
          <div>
            <dt className="text-xs font-medium text-slate-500">
              Monto original
            </dt>
            <dd className="mt-1 text-xl font-semibold text-slate-900 tabular-nums">
              {formatMoney(result.amount_original, result.currency)}
            </dd>
          </div>
          <div>
            <dt className="text-xs font-medium text-slate-500">
              Equivalente en USD
            </dt>
            <dd className="mt-1 text-xl font-semibold text-slate-900 tabular-nums">
              {formatMoney(result.amount_usd, "USD")}
            </dd>
          </div>
        </dl>

        <section aria-labelledby="policy-citation-heading">
          <h3
            id="policy-citation-heading"
            className="text-xs font-medium tracking-wide text-slate-500 uppercase"
          >
            Política aplicable (RAG)
          </h3>
          {result.policy_citation ? (
            <blockquote className="mt-2 rounded-r-lg border-l-4 border-slate-900 bg-slate-50 px-4 py-3 text-sm text-slate-800 italic">
              {result.policy_citation}
            </blockquote>
          ) : (
            <p className="mt-2 text-sm text-slate-500 italic">
              Sin política aplicable encontrada.
            </p>
          )}
        </section>

        <section aria-labelledby="reasoning-heading">
          <h3
            id="reasoning-heading"
            className="text-xs font-medium tracking-wide text-slate-500 uppercase"
          >
            Razonamiento
          </h3>
          <p className="mt-2 text-sm leading-relaxed text-slate-700">
            {result.reasoning}
          </p>
        </section>
      </div>
    </article>
  );
};