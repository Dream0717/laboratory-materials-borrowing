import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api } from "../api/client";
import { Field, TextInput } from "../components/ui/Field";
import { LiquidButton } from "../components/ui/LiquidButton";
import { Panel } from "../components/ui/Panel";

export default function RegisterPage() {
  const navigate = useNavigate();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [email, setEmail] = useState("");
  const [displayName, setDisplayName] = useState("");
  const [error, setError] = useState("");
  const [done, setDone] = useState(false);

  async function doRegister() {
    setError("");
    try {
      await api("/api/auth/register", {
        method: "POST",
        body: JSON.stringify({
          username,
          password,
          email,
          display_name: displayName,
        }),
      });
      setDone(true);
    } catch (err) {
      setError(err instanceof Error ? err.message : "????");
    }
  }

  function onSubmit(e: FormEvent) {
    e.preventDefault();
    void doRegister();
  }

  if (done) {
    return (
      <Panel title="???" className="max-w-lg">
        <p className="text-ink-mute">???????</p>
        <button type="button" className="ghost-btn mt-4" onClick={() => navigate("/login")}>
          ???
        </button>
      </Panel>
    );
  }

  return (
    <Panel title="??" className="max-w-lg">
      <form className="grid gap-4" onSubmit={onSubmit}>
        <Field label="???">
          <TextInput
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            placeholder="???HikLink???"
            required
          />
        </Field>
        <Field label="???">
          <TextInput value={displayName} onChange={(e) => setDisplayName(e.target.value)} />
        </Field>
        <Field label="??">
          <TextInput
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />
        </Field>
        <Field label="??">
          <TextInput
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            minLength={6}
            required
          />
        </Field>
        {error ? <p className="text-sm text-rose-600">{error}</p> : null}
        <button type="submit" className="sr-only">
          ??
        </button>
      </form>
      <div className="mt-3">
        <LiquidButton label="??" onClick={() => void doRegister()} />
      </div>
      <p className="mt-4 text-sm text-ink-mute">
        <Link className="text-optic no-underline" to="/login">
          ??
        </Link>
      </p>
    </Panel>
  );
}
