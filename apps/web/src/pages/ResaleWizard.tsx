import { useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { api } from "../api/client";
import { BarcodeText } from "../components/ui/BarcodeText";
import { DissolveUploader } from "../components/ui/DissolveUploader";
import { LiquidButton } from "../components/ui/LiquidButton";
import { Panel } from "../components/ui/Panel";

export default function ResaleWizard() {
  const { barcode = "" } = useParams();
  const navigate = useNavigate();
  const [files, setFiles] = useState<File[]>([]);
  const [error, setError] = useState("");

  async function submit() {
    setError("");
    if (!files.length) {
      setError("??????");
      return;
    }
    const body = new FormData();
    body.append("barcode", barcode);
    files.forEach((f) => body.append("files", f));
    try {
      await api("/api/resales", { method: "POST", body });
      navigate("/mine");
    } catch (err) {
      setError(err instanceof Error ? err.message : "????");
    }
  }

  return (
    <Panel title="??">
      <BarcodeText value={barcode} />
      <p className="mb-2 mt-4 text-sm text-ink-mute">??</p>
      <DissolveUploader multiple accept="image/*,.pdf" onFiles={(picked) => setFiles(picked)} />
      {error ? <p className="mt-3 text-sm text-rose-600">{error}</p> : null}
      <div className="mt-4">
        <LiquidButton label="??" onClick={() => void submit()} />
      </div>
    </Panel>
  );
}
