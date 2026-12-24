import type { components } from "./api";

export type AuditResult = components["schemas"]["AuditResult"];
export type AuditStatus = components["schemas"]["AuditStatus"];

export const AUDIT_STATUSES = [
  "approved",
  "rejected",
  "pending_human_review",
] as const satisfies readonly AuditStatus[];
