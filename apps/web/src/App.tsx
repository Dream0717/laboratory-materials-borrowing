import { BrowserRouter, Link, Navigate, Route, Routes } from "react-router-dom";
import { AuthProvider, useAuth } from "./auth/AuthContext";
import LoginPage from "./pages/LoginPage";
import QueryPage from "./pages/QueryPage";
import RegisterPage from "./pages/RegisterPage";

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
      <Routes>
        <Route path="/" element={<QueryPage />} />
        <Route path="/login" element={user ? <Navigate to="/" replace /> : <LoginPage />} />
        <Route path="/register" element={user ? <Navigate to="/" replace /> : <RegisterPage />} />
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