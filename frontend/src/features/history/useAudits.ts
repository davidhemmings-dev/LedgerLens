import { useCallback, useEffect, useState } from "react";
import { ApiError, fetchAudits, isAbortError } from "../../lib/api";
import type { AuditResult, AuditStatus } from "../../types/domain";

interface UseAuditsResult {
  audits: AuditResult[];
  isLoading: boolean;
  error: string | null;
  retry: () => void;
}

export const useAudits = (
  status: AuditStatus | undefined,
  refreshKey: number,
): UseAuditsResult => {
  const [audits, setAudits] = useState<AuditResult[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [retryCount, setRetryCount] = useState(0);

  const retry = useCallback(() => {
    setRetryCount((prev) => prev + 1);
  }, []);

  useEffect(() => {
    const controller = new AbortController();

    async function load() {
      setIsLoading(true);
      setError(null);

      try {
        const data = await fetchAudits(status, controller.signal);
        if (!controller.signal.aborted) {
          setAudits(data);
        }
      } catch (err) {
        if (isAbortError(err)) {
          return;
        }
        if (!controller.signal.aborted) {
          const message =
            err instanceof ApiError
              ? err.detail
              : "No se pudo cargar el historial de rendiciones.";
          setError(message);
        }
      } finally {
        if (!controller.signal.aborted) {
          setIsLoading(false);
        }
      }
    }

    void load();

    return () => {
      controller.abort();
    };
  }, [status, refreshKey, retryCount]);

  return { audits, isLoading, error, retry };
};
