import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";
import { Field, TextInput } from "../components/ui/Field";
import { LiquidButton } from "../components/ui/LiquidButton";
import { Panel } from "../components/ui/Panel";

export default function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  async function doLogin() {
    setError("");
    try {
      await login(username, password);
      navigate("/");
    } catch (err) {
      setError(err instanceof Error ? err.message : "????");
    }
  }

  function onSubmit(e: FormEvent) {
    e.preventDefault();
    void doLogin();
  }

  return (
    <Panel title="??" className="max-w-lg">
      <form className="grid gap-4" onSubmit={onSubmit}>
        <Field label="???">
          <TextInput value={username} onChange={(e) => setUsername(e.target.value)} required />
        </Field>
        <Field label="??">
          <TextInput
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />
        </Field>
        {error ? <p className="text-sm text-rose-600">{error}</p> : null}
        <button type="submit" className="sr-only">
          ??
        </button>
      </form>
      <div className="mt-3">
        <LiquidButton label="??" onClick={() => void doLogin()} />
      </div>
      <p className="mt-4 text-sm text-ink-mute">
        <Link className="text-optic no-underline" to="/register">
          ??
        </Link>
      </p>
    </Panel>
  );
}
