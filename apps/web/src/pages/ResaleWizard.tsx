import { useState, type FormEvent } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { api } from "../api/client";

export default function ResaleWizard() {
  const { barcode = "" } = useParams();
  const navigate = useNavigate();
  const [files, setFiles] = useState<FileList | null>(null);
  const [error, setError] = useState("");

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setError("");
    if (!files || files.length === 0) {
      setError("需要证明文件");
      return;
    }
    const body = new FormData();
    body.append("barcode", barcode);
    Array.from(files).forEach((f) => body.append("files", f));
    try {
      await api("/api/resales", { method: "POST", body });
      navigate("/mine");
    } catch (err) {
      setError(err instanceof Error ? err.message : "提交失败");
    }
  }

  return (
    <form className="panel form" onSubmit={onSubmit}>
      <h1>转销</h1>
      <p className="muted">{barcode}</p>
      <label>
        证明
        <input
          type="file"
          accept="image/*,.pdf"
          multiple
          onChange={(e) => setFiles(e.target.files)}
        />
      </label>
      {error ? <p className="error">{error}</p> : null}
      <button type="submit">提交</button>
    </form>
  );
}