import type { AuditResult } from "../../types/domain";
import {
  useState,
  useRef,
  useId,
  useEffect,
  type DragEvent,
  type ChangeEvent,
} from "react";
import { ApiError, uploadAudit } from "../../lib/api";
import { ACCEPT_ATTR, validateReceipt } from "./validation";
interface ReceiptUploadProps {
  onAuditComplete: (result: AuditResult) => void;
}

const getUploadErrorMessage = (err: unknown): string => {
  if (err instanceof ApiError) {
    switch (err.status) {
      case 400:
        return "El archivo está vacío. Selecciona un comprobante válido.";
      case 413:
        return "El archivo supera el límite máximo de 10 MB.";
      case 415:
        return "Tipo de archivo no soportado. Sube un PDF, JPG o PNG.";
      case 502:
        return "Error temporal al procesar el comprobante con IA. Por favor, reintenta.";
      default:
        return (
          err.message || `Error inesperado del servidor (HTTP ${err.status}).`
        );
    }
  }

  return "No se pudo conectar con el servidor. Verifica tu conexión e inténtalo de nuevo.";
};

export const ReceiptUpload = ({ onAuditComplete }: ReceiptUploadProps) => {
  const [isUploading, setIsUploading] = useState<boolean>(false);
  const [isDragging, setIsDragging] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  const abortRef = useRef<AbortController | null>(null);
  const inputId = useId();

  useEffect(() => {
    return () => {
      abortRef.current?.abort();
    };
  }, []);

  const handleFile = async (file: File) => {
    const validationError = validateReceipt(file);
    if (validationError) {
      setError(validationError);
      return;
    }
    abortRef.current?.abort();

    const controller = new AbortController();
    abortRef.current = controller;

    setError(null);
    setIsUploading(true);

    try {
      const result = await uploadAudit(file, controller.signal);
      onAuditComplete(result);
    } catch (err) {
      if (err instanceof DOMException && err.name === "AbortError") {
        return;
      }
      setError(getUploadErrorMessage(err));
    } finally {
      if (abortRef.current === controller) {
        abortRef.current = null;
        setIsUploading(false);
      }
    }
  };

  const handleCancel = () => {
    abortRef.current?.abort();
  };

  const handleDragOver = (event: DragEvent<HTMLDivElement>) => {
    event.preventDefault();
    if (!isDragging) {
      setIsDragging(true);
    }
  };

  const handleInputChange = (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.currentTarget.files?.[0];
    // Resetea el input para permitir volver a elegir exactamente el mismo archivo
    event.currentTarget.value = "";

    if (file) {
      void handleFile(file);
    }
  };

  const handleDragLeave = (event: DragEvent<HTMLDivElement>) => {
    event.preventDefault();
    setIsDragging(false);
  };

  const handleDrop = (event: DragEvent<HTMLDivElement>) => {
    event.preventDefault();
    setIsDragging(false);

    const file = event.dataTransfer.files[0];
    if (file) {
      void handleFile(file);
    }
  };

  return (
    <div className="space-y-3">
      <div
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        aria-busy={isUploading}
        className={`flex flex-col items-center justify-center rounded-xl border-2 border-dashed p-8 text-center transition-colors ${
          isDragging
            ? "border-blue-500 bg-blue-50"
            : "border-slate-300 bg-slate-50"
        }`}
      >
        <input
          id={inputId}
          type="file"
          accept={ACCEPT_ATTR}
          onChange={handleInputChange}
          disabled={isUploading}
          className="sr-only"
        />

        <p className="text-sm text-slate-700">
          {isUploading
            ? "Analizando comprobante..."
            : "Arrastra tu comprobante (PDF, JPG o PNG) aquí"}
        </p>

        <div className="mt-4 flex items-center gap-3">
          <label
            htmlFor={inputId}
            className={`cursor-pointer rounded-lg bg-slate-900 px-4 py-2 text-sm font-medium text-white transition hover:bg-slate-800 ${
              isUploading ? "pointer-events-none opacity-50" : ""
            }`}
          >
            Seleccionar archivo
          </label>

          {isUploading && (
            <button
              type="button"
              onClick={handleCancel}
              className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-700 transition hover:bg-slate-100"
            >
              Cancelar
            </button>
          )}
        </div>
      </div>

      {error && (
        <div
          role="alert"
          className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700"
        >
          {error}
        </div>
      )}
    </div>
  );
};
