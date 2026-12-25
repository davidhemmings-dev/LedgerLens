import "./App.css";
import { ReceiptUpload } from "./features/ReceiptUpload.tsx";
function App() {
  return <ReceiptUpload onAuditComplete={(result) => console.log(result)} />;
}

export default App;
