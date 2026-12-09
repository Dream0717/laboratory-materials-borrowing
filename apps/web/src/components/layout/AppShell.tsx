import type { ReactNode } from "react";
import { Link, useLocation } from "react-router-dom";
import { useAuth } from "../../auth/AuthContext";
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
  const location = useLocation();
  const path = location.pathname;

  if (loading) {
    return (
      <div className="mx-auto flex min-h-screen max-w-6xl items-center justify-center px-4 text-ink-mute">
        �?
      </div>
    );
  }

  return (
    <div className="mx-auto min-h-screen max-w-6xl px-4 pb-16 pt-5 md:px-6">
      <header className="glass-header mb-6">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <Link to="/" className="text-lg font-semibold tracking-[0.08em] text-ink-text no-underline">
            物料台账
          </Link>
          <nav className="glass-nav">
            <Chip to="/" active={path === "/"}>
              查询
            </Chip>
            {user?.status === "active" ? (
              <>
                <Chip
                  to="/handle"
                  active={
                    path.startsWith("/handle") ||
                    path.startsWith("/borrow") ||
                    path.startsWith("/resale")
                  }
                >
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
              <>
                <Chip to="/login" active={path === "/login"}>
                  登录
                </Chip>
                <Chip to="/register" active={path === "/register"}>
                  注册
                </Chip>
              </>
            ) : (
              <>
                <span className="font-mono text-xs text-barcode">{user.username}</span>
                <button type="button" className="ghost-btn" onClick={logout}>
                  退�?
                </button>
              </>
            )}
          </nav>
        </div>
      </header>

      <AdminTodoHost />
      <main className="grid gap-5">{children}</main>
    </div>
  );
}