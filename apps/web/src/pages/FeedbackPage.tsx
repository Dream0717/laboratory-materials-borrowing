import { useState, type FormEvent } from "react";
import { api } from "../api/client";
import { Field, TextArea } from "../components/ui/Field";
import { LiquidButton } from "../components/ui/LiquidButton";
import { Panel } from "../components/ui/Panel";

export default function FeedbackPage() {
  const [body, setBody] = useState("");
  const [error, setError] = useState("");
  const [ok, setOk] = useState(false);

  async function submit() {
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

  function onSubmit(e: FormEvent) {
    e.preventDefault();
    void submit();
  }

  return (
    <Panel title="意见反馈" className="max-w-xl">
      <form className="grid gap-4" onSubmit={onSubmit}>
        <Field label="内容">
          <TextArea value={body} onChange={(e) => setBody(e.target.value)} rows={5} required />
        </Field>
        {error ? <p className="text-sm text-rose-300">{error}</p> : null}
        {ok ? <p className="text-sm text-optic">已提交</p> : null}
        <button type="submit" className="sr-only">
          提交
        </button>
      </form>
      <div className="mt-2">
        <LiquidButton label="提交" onClick={() => void submit()} height={88} />
      </div>
    </Panel>
  );
}