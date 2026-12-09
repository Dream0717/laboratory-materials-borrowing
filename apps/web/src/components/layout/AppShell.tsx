import { useMemo, type ReactNode } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../../auth/AuthContext";
import { LiquidGlassNavigation } from "../leibox/liquid-glass-navigation/LiquidGlassNavigation";
import AdminTodoHost from "../AdminTodoHost";

function Chip({
  to,
  children,
  active,
}: {
  to: string;
  children: ReactNode;
  active?: boolean;
}) {
  return (
    <Link to={to} className={`glass-chip ${active ? "glass-chip-active" : ""}`}>
      {children}
    </Link>
  );
}

export function AppShell({ children }: { children: ReactNode }) {
  const { user, logout, loading } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  const glassOptions = useMemo(
    () => ({
      height: 168,
      onAction: (menu: "product" | "resources" | "company", _label: string) => {
        // LeiBox demo groups → 业务路由映射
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

  const path = location.pathname;

  return (
    <div className="mx-auto min-h-screen max-w-6xl px-4 pb-16 pt-5 md:px-6">
      <header className="mb-7 grid gap-4">
        <div className="flex flex-wrap items-end justify-between gap-3">
          <div>
            <Link
              to="/"
              className="text-xl font-semibold tracking-[0.12em] text-ink-text no-underline"
            >
              物料台账
            </Link>
            <p className="mt-1 text-xs text-ink-mute">玻璃折射导航 · 工位台账</p>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            {user ? (
              <>
                <span className="font-mono text-xs text-barcode">{user.username}</span>
                <button type="button" className="ghost-btn" onClick={logout}>
                  退出
                </button>
              </>
            ) : (
              <Chip to="/login" active={path === "/login"}>
                登录
              </Chip>
            )}
          </div>
        </div>

        {/* LeiBox liquid-glass-navigation：全站主视觉导航 */}
        <div className="glass-stage">
          <LiquidGlassNavigation options={glassOptions} className="relative z-[1] w-full" />
        </div>

        {/* 玻璃芯片：覆盖演示菜单未覆盖的业务入口 */}
        <nav className="flex flex-wrap gap-2">
          <Chip to="/" active={path === "/"}>
            查询
          </Chip>
          {user?.status === "active" ? (
            <>
              <Chip to="/handle" active={path.startsWith("/handle") || path.startsWith("/borrow") || path.startsWith("/resale")}>
                办理
              </Chip>
              <Chip to="/mine" active={path.startsWith("/mine")}>
                我的
              </Chip>
              <Chip to="/feedback" active={path.startsWith("/feedback")}>
                反馈
              </Chip>
            </>
          ) : null}
          {user?.role === "admin" ? (
            <Chip to="/admin/todos" active={path.startsWith("/admin")}>
              待办
            </Chip>
          ) : null}
          {!user ? (
            <Chip to="/register" active={path === "/register"}>
              注册
            </Chip>
          ) : null}
        </nav>
      </header>

      <AdminTodoHost />
      <main className="grid gap-5">{children}</main>
    </div>
  );
}