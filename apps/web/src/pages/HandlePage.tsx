import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api } from "../api/client";

type Material = {
  id: number;
  barcode: string;
  product_type: string;
  product_name: string;
  serial_number: string;
  status: string;
  deposit_amount: number | null;
};

export default function HandlePage() {
  const navigate = useNavigate();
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
      <h1>办理</h1>
      <form className="form row" onSubmit={onSubmit}>
        <input value={code} onChange={(e) => setCode(e.target.value)} placeholder="条码" required />
        <button type="submit">定位</button>
      </form>
      {error ? <p className="error">{error}</p> : null}
      {item ? (
        <div className="stack">
          <p>
            {item.product_type} / {item.product_name} / {item.serial_number}
          </p>
          <p className="muted">{item.status}</p>
          {item.status === "in_stock" ? (
            <div className="actions">
              <button type="button" onClick={() => navigate(`/borrow/${encodeURIComponent(item.barcode)}`)}>
                借用
              </button>
              <button type="button" className="secondary" onClick={() => navigate(`/resale/${encodeURIComponent(item.barcode)}`)}>
                转销
              </button>
            </div>
          ) : null}
          <Link to="/">返回查询</Link>
        </div>
      ) : null}
    </section>
  );
}