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
      setError(err instanceof Error ? err.message : "????");
    }
  }

  function onSubmit(e: FormEvent) {
    e.preventDefault();
    void submit();
  }

  return (
    <Panel title="????" className="max-w-xl">
      <form className="grid gap-4" onSubmit={onSubmit}>
        <Field label="??">
          <TextArea value={body} onChange={(e) => setBody(e.target.value)} rows={5} required />
        </Field>
        {error ? <p className="text-sm text-rose-600">{error}</p> : null}
        {ok ? <p className="text-sm text-optic">???</p> : null}
        <button type="submit" className="sr-only">
          ??
        </button>
      </form>
      <div className="mt-3">
        <LiquidButton label="??" onClick={() => void submit()} />
      </div>
    </Panel>
  );
}
