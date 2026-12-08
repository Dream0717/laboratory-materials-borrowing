import type { ReactNode } from "react";
import { BrowserRouter, Link, Navigate, Route, Routes } from "react-router-dom";
import AdminTodoHost from "./components/AdminTodoHost";
import { AuthProvider, useAuth } from "./auth/AuthContext";
import ApprovalsPage from "./pages/admin/ApprovalsPage";
import BorrowWizard from "./pages/BorrowWizard";
import FeedbackPage from "./pages/FeedbackPage";
import HandlePage from "./pages/HandlePage";
import LoginPage from "./pages/LoginPage";
import MyRequestsPage from "./pages/MyRequestsPage";
import QueryPage from "./pages/QueryPage";
import RegisterPage from "./pages/RegisterPage";
import ResaleWizard from "./pages/ResaleWizard";

function RequireActive({ children }: { children: ReactNode }) {
  const { user } = useAuth();
  if (!user) return <Navigate to="/login" replace />;
  if (user.status !== "active") return <Navigate to="/" replace />;
  return children;
}

function Shell() {
  const { user, logout, loading } = useAuth();

  if (loading) {
    return <main className="app-shell">…</main>;
  }

  return (
    <div className="app-shell">
      <header className="topbar">
        <Link to="/" className="brand">
          物料台账
        </Link>
        <nav>
          <Link to="/">查询</Link>
          {user?.status === "active" ? <Link to="/handle">办理</Link> : null}
          {user?.status === "active" ? <Link to="/mine">我的</Link> : null}
          {user?.status === "active" ? <Link to="/feedback">反馈</Link> : null}
          {user?.role === "admin" ? <Link to="/admin/todos">待办</Link> : null}
          {user ? (
            <>
              <span className="muted">{user.username}</span>
              <button type="button" className="linkish" onClick={logout}>
                退出
              </button>
            </>
          ) : (
            <Link to="/login">登录</Link>
          )}
        </nav>
      </header>
      <AdminTodoHost />
      <Routes>
        <Route path="/" element={<QueryPage />} />
        <Route path="/login" element={user ? <Navigate to="/" replace /> : <LoginPage />} />
        <Route path="/register" element={user ? <Navigate to="/" replace /> : <RegisterPage />} />
        <Route
          path="/handle"
          element={
            <RequireActive>
              <HandlePage />
            </RequireActive>
          }
        />
        <Route
          path="/borrow/:barcode"
          element={
            <RequireActive>
              <BorrowWizard />
            </RequireActive>
          }
        />
        <Route
          path="/resale/:barcode"
          element={
            <RequireActive>
              <ResaleWizard />
            </RequireActive>
          }
        />
        <Route
          path="/mine"
          element={
            <RequireActive>
              <MyRequestsPage />
            </RequireActive>
          }
        />
        <Route
          path="/feedback"
          element={
            <RequireActive>
              <FeedbackPage />
            </RequireActive>
          }
        />
        <Route
          path="/admin/todos"
          element={
            <RequireActive>
              <ApprovalsPage />
            </RequireActive>
          }
        />
      </Routes>
    </div>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Shell />
      </BrowserRouter>
    </AuthProvider>
  );
}