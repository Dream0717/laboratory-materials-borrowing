import { useEffect, useState } from "react";
import { api } from "../../api/client";
import { Panel } from "../../components/ui/Panel";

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
    <Panel title="待办">
      {error ? <p className="text-sm text-rose-300">{error}</p> : null}
      <ul className="mt-2 grid gap-3">
        {notes.map((n) => (
          <li
            key={n.id}
            className="flex flex-wrap items-center justify-between gap-3 rounded-control border border-white/10 bg-white/[0.03] px-3 py-3 backdrop-blur-sm"
          >
            <span className="text-sm">
              {n.title} · {n.ref_type} #{n.ref_id}
            </span>
            <span className="flex flex-wrap gap-2">
              {n.kind === "user_register" && n.ref_id ? (
                <button type="button" className="ghost-btn" onClick={() => void approveUser(n.ref_id!)}>
                  确认
                </button>
              ) : null}
              {n.kind === "borrow_deposit" && n.ref_id ? (
                <>
                  <button
                    type="button"
                    className="ghost-btn border-optic/50 text-optic"
                    onClick={() => void approveBorrow(n.ref_id!)}
                  >
                    通过
                  </button>
                  <button
                    type="button"
                    className="ghost-btn"
                    onClick={() => void rejectBorrow(n.ref_id!)}
                  >
                    驳回
                  </button>
                </>
              ) : null}
              {n.kind === "resale" && n.ref_id ? (
                <button
                  type="button"
                  className="ghost-btn border-optic/50 text-optic"
                  onClick={() => void approveResale(n.ref_id!)}
                >
                  通过
                </button>
              ) : null}
            </span>
          </li>
        ))}
        {!notes.length && !error ? <li className="text-sm text-ink-mute">暂无</li> : null}
      </ul>
    </Panel>
  );
}