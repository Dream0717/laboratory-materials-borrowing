import type { ReactNode } from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { AuthProvider, useAuth } from "./auth/AuthContext";
import { AppShell } from "./components/layout/AppShell";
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

function ShellRoutes() {
  const { user } = useAuth();
  return (
    <AppShell>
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
    </AppShell>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <ShellRoutes />
      </BrowserRouter>
    </AuthProvider>
  );
}