import type { AuditResult, AuditStatus } from "../types/domain";

const RAW_BASE_URL: string | undefined = import.meta.env.VITE_API_URL;

if (!RAW_BASE_URL) {
  throw new Error("Missing VITE_API_URL environment variable");
}

const baseUrl = RAW_BASE_URL.replace(/\/+$/, "");

export class ApiError extends Error {
  readonly status: number;
  readonly detail: string;

  constructor(status: number, detail: string) {
    super(detail);
    this.name = "ApiError";
    this.status = status;
    this.detail = detail;
  }
}

export const isAbortError = (err: unknown): boolean =>
  (err instanceof DOMException || err instanceof Error) &&
  err.name === "AbortError";

const parseErrorDetail = async (response: Response): Promise<string> => {
  let data: unknown;
  const fallback = `HTTP ${response.status}`;

  try {
    data = await response.json();
  } catch {
    return fallback;
  }

  if (typeof data !== "object" || data === null || !("detail" in data)) {
    return fallback;
  }

  const { detail } = data;

  if (typeof detail === "string") {
    return detail.trim() || fallback;
  }

  if (Array.isArray(detail)) {
    const messages = detail
      .map((item: unknown) => {
        if (
          typeof item === "object" &&
          item !== null &&
          "msg" in item &&
          typeof item.msg === "string"
        ) {
          return item.msg.trim();
        }
        return null;
      })
      .filter((msg): msg is string => msg !== null && msg.length > 0);

    if (messages.length > 0) {
      return messages.join("; ");
    }
  }

  return fallback;
};

const requestJson = async <T>(url: string, init?: RequestInit): Promise<T> => {
  const response = await fetch(url, init);

  if (!response.ok) {
    throw new ApiError(response.status, await parseErrorDetail(response));
  }

  return (await response.json()) as T;
};

export const getHealth = (
  signal?: AbortSignal,
): Promise<Record<string, string>> =>
  requestJson<Record<string, string>>(`${baseUrl}/health`, {
    method: "GET",
    signal,
  });

export const fetchAudits = (
  status?: AuditStatus,
  signal?: AbortSignal,
): Promise<AuditResult[]> => {
  const requestUrl = status
    ? `${baseUrl}/audits?${new URLSearchParams({ status })}`
    : `${baseUrl}/audits`;

  return requestJson<AuditResult[]>(requestUrl, {
    method: "GET",
    signal,
  });
};

export const uploadAudit = (
  file: File,
  signal?: AbortSignal,
): Promise<AuditResult> => {
  const formData = new FormData();
  formData.append("file", file);

  return requestJson<AuditResult>(`${baseUrl}/audits`, {
    method: "POST",
    signal,
    body: formData,
  });
};
