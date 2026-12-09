import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api/client";
import { useAuth } from "../auth/AuthContext";

type Note = { id: number; title: string };

export default function AdminTodoHost() {
  const { user } = useAuth();
  const [open, setOpen] = useState(false);
  const [notes, setNotes] = useState<Note[]>([]);

  useEffect(() => {
    if (!user || user.role !== "admin") return;
    let alive = true;
    const tick = async () => {
      try {
        const data = await api<Note[]>("/api/admin/notifications/pending");
        if (!alive) return;
        setNotes(data);
        if (data.length > 0) setOpen(true);
      } catch {
        /* ignore */
      }
    };
    void tick();
    const id = window.setInterval(() => void tick(), 15000);
    return () => {
      alive = false;
      window.clearInterval(id);
    };
  }, [user]);

  if (!user || user.role !== "admin" || !open || notes.length === 0) return null;

  return (
    <div className="fixed inset-0 z-40 grid place-items-center bg-black/50 p-4 backdrop-blur-sm">
      <div className="glass-panel w-full max-w-md p-5">
        <h2 className="mb-3 text-lg font-semibold">待处理</h2>
        <ul className="mb-4 grid gap-2 text-sm text-ink-mute">
          {notes.slice(0, 5).map((n) => (
            <li key={n.id}>{n.title}</li>
          ))}
        </ul>
        <div className="flex gap-3">
          <Link
            className="ghost-btn border-optic/50 text-optic no-underline"
            to="/admin/todos"
            onClick={() => setOpen(false)}
          >
            查看
          </Link>
          <button type="button" className="ghost-btn" onClick={() => setOpen(false)}>
            关闭
          </button>
        </div>
      </div>
    </div>
  );
}