const ALLOWED_MIME_TYPES = [
  "application/pdf",
  "image/jpeg",
  "image/png",
] as const;
const MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024;
export const ACCEPT_ATTR = ALLOWED_MIME_TYPES.join(",");

export const validateReceipt = (file: File): string | null => {
  if (file.size === 0) return "Archivo vacio no es valido";
  if (!ALLOWED_MIME_TYPES.some((type) => type === file.type)) {
    return `Tipo de archivo no soportado: ${file.type || "desconocido"} `;
  }
  if (file.size > MAX_FILE_SIZE_BYTES) return "El archivo es muy pesado";

  return null;
};
