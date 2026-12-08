import { useMemo, type ReactNode } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../../auth/AuthContext";
import { LiquidGlassNavigation } from "../leibox/liquid-glass-navigation/LiquidGlassNavigation";
import AdminTodoHost from "../AdminTodoHost";

export function AppShell({ children }: { children: ReactNode }) {
  const { user, logout, loading } = useAuth();
  const navigate = useNavigate();

  const glassOptions = useMemo(
    () => ({
      height: 108,
      onAction: (menu: "product" | "resources" | "company", _label: string) => {
        if (menu === "product") navigate(user?.status === "active" ? "/handle" : "/login");
        if (menu === "resources") navigate(user?.status === "active" ? "/mine" : "/login");
        if (menu === "company") navigate("/");
      },
    }),
    [navigate, user?.status],
  );

  if (loading) {
    return (
      <div className="mx-auto flex min-h-screen max-w-6xl items-center justify-center px-4 text-ink-mute">
        …
      </div>
    );
  }

  return (
    <div className="mx-auto min-h-screen max-w-6xl px-4 pb-16 pt-6 md:px-6">
      <header className="mb-6 grid gap-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <Link to="/" className="text-lg font-semibold tracking-[0.08em] text-ink-text no-underline">
            物料台账
          </Link>
          <nav className="flex flex-wrap items-center gap-3 text-sm">
            <Link className="text-ink-mute no-underline hover:text-optic" to="/">
              查询
            </Link>
            {user?.status === "active" ? (
              <>
                <Link className="text-ink-mute no-underline hover:text-optic" to="/handle">
                  办理
                </Link>
                <Link className="text-ink-mute no-underline hover:text-optic" to="/mine">
                  我的
                </Link>
                <Link className="text-ink-mute no-underline hover:text-optic" to="/feedback">
                  反馈
                </Link>
              </>
            ) : null}
            {user?.role === "admin" ? (
              <Link className="text-ink-mute no-underline hover:text-optic" to="/admin/todos">
                待办
              </Link>
            ) : null}
            {user ? (
              <>
                <span className="font-mono text-xs text-barcode">{user.username}</span>
                <button type="button" className="ghost-btn" onClick={logout}>
                  退出
                </button>
              </>
            ) : (
              <Link className="ghost-btn no-underline" to="/login">
                登录
              </Link>
            )}
          </nav>
        </div>
        <div className="overflow-hidden rounded-panel border border-ink-line/60 bg-ink-panel/50">
          <LiquidGlassNavigation options={glassOptions} className="w-full" />
        </div>
      </header>
      <AdminTodoHost />
      {children}
    </div>
  );
}