import { useState } from "react";
import "./App.css";
import { ReceiptUpload } from "./features/upload/ReceiptUpload.tsx";
import type { AuditResult } from "./types/domain.ts";
import { AuditResultCard } from "./features/audit/AuditResultCard.tsx";


function App() {
  const [latestAudit, setLatestAudit] = useState<AuditResult | null>(null)
  return <>
   <ReceiptUpload onAuditComplete={(result) => {
    if (result) {
      setLatestAudit(result)
    }
  }} />

  {latestAudit ? <AuditResultCard result={latestAudit}/> : null}
  </>
 
}

export default App;
