export const ALLOWED_MIME_TYPES = [
  "application/pdf",
  "image/jpeg",
  "image/png",
] as const;

export const MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024;
export const ACCEPT_ATTR = ALLOWED_MIME_TYPES.join(",");

export const validateReceipt = (file: File): string | null => {
  if (file.size === 0) {
    return "El archivo está vacío. Selecciona un comprobante válido.";
  }

  if (!ALLOWED_MIME_TYPES.some((type) => type === file.type)) {
    return `Tipo de archivo no soportado (${file.type || "desconocido"}). Sube un PDF, JPG o PNG.`;
  }

  if (file.size > MAX_FILE_SIZE_BYTES) {
    return "El archivo supera el límite máximo de 10 MB.";
  }

  return null;
};
