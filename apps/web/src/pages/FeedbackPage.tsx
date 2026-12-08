import { useState, type FormEvent } from "react";
import { api } from "../api/client";

export default function FeedbackPage() {
  const [body, setBody] = useState("");
  const [error, setError] = useState("");
  const [ok, setOk] = useState(false);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setError("");
    setOk(false);
    try {
      await api("/api/feedback", { method: "POST", body: JSON.stringify({ body }) });
      setBody("");
      setOk(true);
    } catch (err) {
      setError(err instanceof Error ? err.message : "提交失败");
    }
  }

  return (
    <form className="panel form" onSubmit={onSubmit}>
      <h1>意见反馈</h1>
      <label>
        内容
        <textarea value={body} onChange={(e) => setBody(e.target.value)} rows={5} required />
      </label>
      {error ? <p className="error">{error}</p> : null}
      {ok ? <p className="muted">已提交</p> : null}
      <button type="submit">提交</button>
    </form>
  );
}