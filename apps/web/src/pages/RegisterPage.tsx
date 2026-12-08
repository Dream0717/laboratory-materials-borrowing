import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api } from "../api/client";

export default function RegisterPage() {
  const navigate = useNavigate();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [email, setEmail] = useState("");
  const [displayName, setDisplayName] = useState("");
  const [error, setError] = useState("");
  const [done, setDone] = useState(false);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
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

  if (done) {
    return (
      <div className="panel">
        <h1>已提交</h1>
        <p className="muted">等待管理员确认</p>
        <button type="button" onClick={() => navigate("/login")}>
          去登录
        </button>
      </div>
    );
  }

  return (
    <form className="panel form" onSubmit={onSubmit}>
      <h1>注册</h1>
      <label>
        用户名
        <input
          value={username}
          onChange={(e) => setUsername(e.target.value)}
          placeholder="请输入HikLink用户名"
          required
        />
      </label>
      <label>
        显示名
        <input value={displayName} onChange={(e) => setDisplayName(e.target.value)} />
      </label>
      <label>
        邮箱
        <input
          type="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          required
        />
      </label>
      <label>
        密码
        <input
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          minLength={6}
          required
        />
      </label>
      {error ? <p className="error">{error}</p> : null}
      <button type="submit">提交</button>
      <p className="muted">
        <Link to="/login">登录</Link>
      </p>
    </form>
  );
}