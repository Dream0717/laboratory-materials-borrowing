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
      setError(err instanceof Error ? err.message : "登录失败");
    }
  }

  function onSubmit(e: FormEvent) {
    e.preventDefault();
    void doLogin();
  }

  return (
    <Panel title="登录" className="max-w-lg">
      <form className="grid gap-4" onSubmit={onSubmit}>
        <Field label="用户名">
          <TextInput value={username} onChange={(e) => setUsername(e.target.value)} required />
        </Field>
        <Field label="密码">
          <TextInput
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />
        </Field>
        {error ? <p className="text-sm text-rose-300">{error}</p> : null}
        <button type="submit" className="sr-only">
          登录
        </button>
      </form>
      <div className="mt-2">
        <LiquidButton label="登录" onClick={() => void doLogin()} height={88} />
      </div>
      <p className="mt-4 text-sm text-ink-mute">
        <Link className="text-optic no-underline" to="/register">
          注册
        </Link>
      </p>
    </Panel>
  );
}