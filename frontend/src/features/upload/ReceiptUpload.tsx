import {
  useEffect,
  useId,
  useRef,
  useState,
  type ChangeEvent,
  type DragEvent,
} from "react";
import { ApiError, isAbortError, uploadAudit } from "../../lib/api";
import type { AuditResult } from "../../types/domain";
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
          err.detail || `Error inesperado del servidor (HTTP ${err.status}).`
        );
    }
  }

  return "No se pudo conectar con el servidor. Verifica que la API esté activa e inténtalo de nuevo.";
};

export const ReceiptUpload = ({ onAuditComplete }: ReceiptUploadProps) => {
  const [isUploading, setIsUploading] = useState(false);
  const [isDragging, setIsDragging] = useState(false);
  const [selectedFileName, setSelectedFileName] = useState<string | null>(null);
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
    setSelectedFileName(file.name);
    setIsUploading(true);

    try {
      const result = await uploadAudit(file, controller.signal);
      onAuditComplete(result);
    } catch (err) {
      if (isAbortError(err)) {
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
    abortRef.current = null;
    setIsUploading(false);
  };

  const handleDragOver = (event: DragEvent<HTMLDivElement>) => {
    event.preventDefault();
    if (isUploading) {
      return;
    }
    if (!isDragging) {
      setIsDragging(true);
    }
  };

  const handleDragLeave = (event: DragEvent<HTMLDivElement>) => {
    event.preventDefault();
    setIsDragging(false);
  };

  const handleDrop = (event: DragEvent<HTMLDivElement>) => {
    event.preventDefault();
    setIsDragging(false);
    if (isUploading) {
      return;
    }

    const file = event.dataTransfer.files[0];
    if (file) {
      void handleFile(file);
    }
  };

  const handleInputChange = (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.currentTarget.files?.[0];
    event.currentTarget.value = "";

    if (file) {
      void handleFile(file);
    }
  };

  return (
    <section
      aria-label="Carga de comprobante"
      className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm"
    >
      <div className="mb-4">
        <h2 className="text-base font-semibold text-slate-900">
          Auditar nuevo comprobante
        </h2>
        <p className="mt-1 text-sm text-slate-600">
          Sube una factura o recibo para extraer montos, validar contra
          políticas RAG y detectar posibles ataques de prompt injection.
        </p>
      </div>

      <div
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        aria-busy={isUploading}
        className={`flex flex-col items-center justify-center rounded-xl border-2 border-dashed px-6 py-8 text-center transition-colors ${
          isDragging
            ? "border-slate-900 bg-slate-100"
            : "border-slate-300 bg-slate-50/70"
        }`}
      >
        <div className="mb-3 flex h-11 w-11 items-center justify-center rounded-full bg-white text-slate-700 shadow-xs ring-1 ring-slate-200">
          {isUploading ? (
            <svg
              aria-hidden="true"
              className="h-5 w-5 animate-spin text-slate-900"
              viewBox="0 0 24 24"
              fill="none"
            >
              <circle
                className="opacity-25"
                cx="12"
                cy="12"
                r="10"
                stroke="currentColor"
                strokeWidth="4"
              />
              <path
                className="opacity-75"
                fill="currentColor"
                d="M4 12a8 8 0 0 1 8-8V0C5.373 0 0 5.373 0 12h4Z"
              />
            </svg>
          ) : (
            <svg
              aria-hidden="true"
              className="h-5 w-5"
              viewBox="0 0 20 20"
              fill="currentColor"
            >
              <path d="M9.25 13.25a.75.75 0 0 0 1.5 0V4.636l2.955 3.129a.75.75 0 0 0 1.09-1.03l-4.25-4.5a.75.75 0 0 0-1.09 0l-4.25 4.5a.75.75 0 1 0 1.09 1.03L9.25 4.636v8.614Z" />
              <path d="M3.5 12.75a.75.75 0 0 0-1.5 0v2.5A2.75 2.75 0 0 0 4.75 18h10.5A2.75 2.75 0 0 0 18 15.25v-2.5a.75.75 0 0 0-1.5 0v2.5c0 .69-.56 1.25-1.25 1.25H4.75c-.69 0-1.25-.56-1.25-1.25v-2.5Z" />
            </svg>
          )}
        </div>

        <p className="text-sm font-medium text-slate-800">
          {isUploading
            ? `Analizando ${selectedFileName ?? "comprobante"} con Gemini + RAG...`
            : "Arrastra tu comprobante aquí o selecciónalo desde tu equipo"}
        </p>
        <p className="mt-1 text-xs text-slate-500">
          Formatos permitidos: PDF, JPG o PNG · Máximo 10 MB
        </p>

        <div className="mt-4 flex items-center gap-3">
          <input
            id={inputId}
            type="file"
            accept={ACCEPT_ATTR}
            onChange={handleInputChange}
            disabled={isUploading}
            className="peer sr-only"
          />
          <label
            htmlFor={inputId}
            className={`cursor-pointer rounded-lg bg-slate-900 px-4 py-2 text-sm font-medium text-white transition hover:bg-slate-800 peer-focus-visible:ring-2 peer-focus-visible:ring-slate-900 peer-focus-visible:ring-offset-2 ${
              isUploading ? "pointer-events-none opacity-50" : ""
            }`}
          >
            Seleccionar archivo
          </label>

          {isUploading && (
            <button
              type="button"
              onClick={handleCancel}
              className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-700 transition hover:bg-slate-100 focus-visible:ring-2 focus-visible:ring-slate-900 focus-visible:outline-none"
            >
              Cancelar
            </button>
          )}
        </div>
      </div>

      {error && (
        <div
          role="alert"
          className="mt-4 rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-800"
        >
          {error}
        </div>
      )}
    </section>
  );
};
