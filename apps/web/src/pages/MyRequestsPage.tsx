import { useEffect, useState } from "react";
import { api } from "../api/client";

type Item = {
  type: string;
  id: number;
  status: string;
  deposit_status?: string | null;
  due_date?: string | null;
};

export default function MyRequestsPage() {
  const [items, setItems] = useState<Item[]>([]);
  const [error, setError] = useState("");

  useEffect(() => {
    api<Item[]>("/api/me/requests")
      .then(setItems)
      .catch((err) => setError(err instanceof Error ? err.message : "加载失败"));
  }, []);

  return (
    <section className="panel">
      <h1>我的申请</h1>
      {error ? <p className="error">{error}</p> : null}
      <ul className="list">
        {items.map((it) => (
          <li key={`${it.type}-${it.id}`}>
            {it.type} #{it.id} · {it.status}
            {it.deposit_status ? ` / 押金 ${it.deposit_status}` : ""}
            {it.due_date ? ` / 应还 ${it.due_date}` : ""}
          </li>
        ))}
      </ul>
    </section>
  );
}