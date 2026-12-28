export const formatMoney = (
  amount: string | null | undefined,
  currency: string | null | undefined,
): string => {
  const trimmedAmount = amount?.trim();
  if (!trimmedAmount) {
    return "—";
  }

  const code = currency?.trim().toUpperCase();
  const fallback = code ? `${trimmedAmount} ${code}` : trimmedAmount;
  const numericAmount = Number(trimmedAmount);

  if (!code || !Number.isFinite(numericAmount)) {
    return fallback;
  }

  try {
    return new Intl.NumberFormat("es-AR", {
      style: "currency",
      currency: code,
    }).format(numericAmount);
  } catch {
    return fallback;
  }
};
