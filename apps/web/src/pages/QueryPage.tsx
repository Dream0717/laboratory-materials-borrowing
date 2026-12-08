import { useState, type FormEvent } from "react";
import { api } from "../api/client";
import { BarcodeText } from "../components/ui/BarcodeText";
import { Field, TextInput } from "../components/ui/Field";
import { LiquidButton } from "../components/ui/LiquidButton";
import { Panel } from "../components/ui/Panel";
import { StatusPill } from "../components/ui/StatusPill";

type Material = {
  id: number;
  product_type: string;
  product_name: string;
  serial_number: string;
  barcode: string;
  status: string;
};

export default function QueryPage() {
  const [code, setCode] = useState("");
  const [item, setItem] = useState<Material | null>(null);
  const [error, setError] = useState("");

  async function runQuery() {
    setError("");
    setItem(null);
    try {
      const data = await api<Material>(
        `/api/materials/by-barcode/${encodeURIComponent(code.trim())}`,
      );
      setItem(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "未找到");
    }
  }

  function onSubmit(e: FormEvent) {
    e.preventDefault();
    void runQuery();
  }

  return (
    <Panel title="查询">
      <form className="grid gap-4 md:grid-cols-[1fr_auto] md:items-end" onSubmit={onSubmit}>
        <Field label="条码">
          <TextInput
            value={code}
            onChange={(e) => setCode(e.target.value)}
            className="font-mono"
            required
          />
        </Field>
        <button type="submit" className="sr-only">
          查询
        </button>
      </form>
      <div className="mt-2">
        <LiquidButton label="查询" onClick={() => void runQuery()} height={88} />
      </div>
      {error ? <p className="mt-3 text-sm text-rose-300">{error}</p> : null}
      {item ? (
        <dl className="mt-6 grid gap-3 border-t border-ink-line/70 pt-4 text-sm">
          <div className="grid grid-cols-[5rem_1fr] gap-2">
            <dt className="text-ink-mute">类型</dt>
            <dd>{item.product_type}</dd>
          </div>
          <div className="grid grid-cols-[5rem_1fr] gap-2">
            <dt className="text-ink-mute">名称</dt>
            <dd>{item.product_name}</dd>
          </div>
          <div className="grid grid-cols-[5rem_1fr] gap-2">
            <dt className="text-ink-mute">序列号</dt>
            <dd className="font-mono text-barcode">{item.serial_number}</dd>
          </div>
          <div className="grid grid-cols-[5rem_1fr] gap-2">
            <dt className="text-ink-mute">条码</dt>
            <dd>
              <BarcodeText value={item.barcode} />
            </dd>
          </div>
          <div className="grid grid-cols-[5rem_1fr] gap-2">
            <dt className="text-ink-mute">状态</dt>
            <dd>
              <StatusPill status={item.status} />
            </dd>
          </div>
        </dl>
      ) : null}
    </Panel>
  );
}