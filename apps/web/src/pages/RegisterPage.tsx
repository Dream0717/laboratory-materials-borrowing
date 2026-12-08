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
      setError(err instanceof Error ? err.message : "注册失败");
    }
  }

  function onSubmit(e: FormEvent) {
    e.preventDefault();
    void doRegister();
  }

  if (done) {
    return (
      <Panel title="已提交" className="max-w-lg">
        <p className="text-ink-mute">等待管理员确认</p>
        <button type="button" className="ghost-btn mt-4" onClick={() => navigate("/login")}>
          去登录
        </button>
      </Panel>
    );
  }

  return (
    <Panel title="注册" className="max-w-lg">
      <form className="grid gap-4" onSubmit={onSubmit}>
        <Field label="用户名">
          <TextInput
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            placeholder="请输入HikLink用户名"
            required
          />
        </Field>
        <Field label="显示名">
          <TextInput value={displayName} onChange={(e) => setDisplayName(e.target.value)} />
        </Field>
        <Field label="邮箱">
          <TextInput
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />
        </Field>
        <Field label="密码">
          <TextInput
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            minLength={6}
            required
          />
        </Field>
        {error ? <p className="text-sm text-rose-300">{error}</p> : null}
        <button type="submit" className="sr-only">
          提交
        </button>
      </form>
      <div className="mt-2">
        <LiquidButton label="提交" onClick={() => void doRegister()} height={88} />
      </div>
      <p className="mt-4 text-sm text-ink-mute">
        <Link className="text-optic no-underline" to="/login">
          登录
        </Link>
      </p>
    </Panel>
  );
}