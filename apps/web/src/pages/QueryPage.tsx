import { useState, type FormEvent } from "react";
import { api } from "../api/client";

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

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setError("");
    setItem(null);
    try {
      const data = await api<Material>(`/api/materials/by-barcode/${encodeURIComponent(code.trim())}`);
      setItem(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "未找到");
    }
  }

  return (
    <section className="panel">
      <h1>查询</h1>
      <form className="form row" onSubmit={onSubmit}>
        <input
          value={code}
          onChange={(e) => setCode(e.target.value)}
          placeholder="条码"
          required
        />
        <button type="submit">查询</button>
      </form>
      {error ? <p className="error">{error}</p> : null}
      {item ? (
        <dl className="kv">
          <div>
            <dt>类型</dt>
            <dd>{item.product_type}</dd>
          </div>
          <div>
            <dt>名称</dt>
            <dd>{item.product_name}</dd>
          </div>
          <div>
            <dt>序列号</dt>
            <dd>{item.serial_number}</dd>
          </div>
          <div>
            <dt>状态</dt>
            <dd>{item.status}</dd>
          </div>
        </dl>
      ) : null}
    </section>
  );
}