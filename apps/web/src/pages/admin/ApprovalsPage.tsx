import { useEffect, useState } from "react";
import { api } from "../../api/client";

type Note = { id: number; kind: string; title: string; ref_type: string; ref_id: number | null };

export default function ApprovalsPage() {
  const [notes, setNotes] = useState<Note[]>([]);
  const [error, setError] = useState("");

  async function load() {
    try {
      setNotes(await api<Note[]>("/api/admin/notifications/pending"));
    } catch (err) {
      setError(err instanceof Error ? err.message : "加载失败");
    }
  }

  useEffect(() => {
    void load();
  }, []);

  async function approveBorrow(id: number) {
    await api(`/api/admin/borrows/${id}/approve`, { method: "POST" });
    await load();
  }

  async function rejectBorrow(id: number) {
    const reason = window.prompt("原因") || "驳回";
    await api(`/api/admin/borrows/${id}/reject`, {
      method: "POST",
      body: JSON.stringify({ reason }),
    });
    await load();
  }

  async function approveUser(id: number) {
    await api(`/api/admin/users/${id}/approve`, { method: "POST" });
    await load();
  }

  async function approveResale(id: number) {
    await api(`/api/admin/resales/${id}/approve`, { method: "POST" });
    await load();
  }

  return (
    <section className="panel">
      <h1>待办</h1>
      {error ? <p className="error">{error}</p> : null}
      <ul className="list">
        {notes.map((n) => (
          <li key={n.id} className="todo-row">
            <span>
              {n.title} · {n.ref_type} #{n.ref_id}
            </span>
            {n.kind === "user_register" && n.ref_id ? (
              <button type="button" onClick={() => void approveUser(n.ref_id!)}>
                确认
              </button>
            ) : null}
            {n.kind === "borrow_deposit" && n.ref_id ? (
              <span className="actions">
                <button type="button" onClick={() => void approveBorrow(n.ref_id!)}>
                  通过
                </button>
                <button type="button" className="secondary" onClick={() => void rejectBorrow(n.ref_id!)}>
                  驳回
                </button>
              </span>
            ) : null}
            {n.kind === "resale" && n.ref_id ? (
              <button type="button" onClick={() => void approveResale(n.ref_id!)}>
                通过
              </button>
            ) : null}
          </li>
        ))}
      </ul>
    </section>
  );
}