import { useEffect, useState } from "react";
import { api } from "../api/client";
import { Panel } from "../components/ui/Panel";
import { StatusPill } from "../components/ui/StatusPill";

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
    <Panel title="我的申请">
      {error ? <p className="text-sm text-rose-300">{error}</p> : null}
      <ul className="mt-2 grid gap-3">
        {items.map((it) => (
          <li
            key={`${it.type}-${it.id}`}
            className="flex flex-wrap items-center justify-between gap-2 rounded-control border border-white/10 bg-white/[0.03] px-3 py-3 backdrop-blur-sm"
          >
            <span className="text-sm">
              {it.type} #{it.id}
              {it.due_date ? ` · ${it.due_date}` : ""}
            </span>
            <span className="flex flex-wrap gap-2">
              <StatusPill status={it.status} />
              {it.deposit_status ? <StatusPill status={it.deposit_status} /> : null}
            </span>
          </li>
        ))}
        {!items.length && !error ? <li className="text-sm text-ink-mute">暂无</li> : null}
      </ul>
    </Panel>
  );
}