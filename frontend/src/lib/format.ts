export const formatMoney = ( amount: string | null | undefined, currency: string | null | undefined ): string => {

    if(!amount) {
        return "-"
    }

    const code = currency?.trim().toUpperCase()
    const fallback = `${amount} ${code ?? ""}`.trim()
    
    try {
        return Intl.NumberFormat("es-AR", { style: "currency", currency: code  }).format(Number(amount))
        
    } catch {
        return fallback
    }

}
