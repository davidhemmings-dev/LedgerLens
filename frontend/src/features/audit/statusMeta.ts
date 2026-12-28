import type { AuditStatus } from "../../types/domain";

export interface StatusStyle {
  label: string;
  filterLabel: string;
  badgeClass: string;
  dotClass: string;
}

export const STATUS_STYLES: Record<AuditStatus, StatusStyle> = {
  approved: {
    label: "Aprobado",
    filterLabel: "Aprobados",
    badgeClass: "border-emerald-200 bg-emerald-50 text-emerald-800",
    dotClass: "bg-emerald-500",
  },
  pending_human_review: {
    label: "Revisión humana",
    filterLabel: "Revisión humana",
    badgeClass: "border-amber-200 bg-amber-50 text-amber-800",
    dotClass: "bg-amber-500",
  },
  rejected: {
    label: "Rechazado",
    filterLabel: "Rechazados",
    badgeClass: "border-red-200 bg-red-50 text-red-800",
    dotClass: "bg-red-500",
  },
};
