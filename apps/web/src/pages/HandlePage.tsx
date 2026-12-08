import { useState, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../api/client";
import { BarcodeText } from "../components/ui/BarcodeText";
import { Field, TextInput } from "../components/ui/Field";
import { LiquidButton } from "../components/ui/LiquidButton";
import { Panel } from "../components/ui/Panel";
import { StatusPill } from "../components/ui/StatusPill";

type Material = {
  id: number;
  barcode: string;
  product_type: string;
  product_name: string;
  serial_number: string;
  status: string;
};

export default function HandlePage() {
  const navigate = useNavigate();
  const [code, setCode] = useState("");
  const [item, setItem] = useState<Material | null>(null);
  const [error, setError] = useState("");

  async function locate() {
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
    void locate();
  }

  return (
    <Panel title="办理">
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
          定位
        </button>
      </form>
      <LiquidButton label="定位" onClick={() => void locate()} height={88} />
      {error ? <p className="mt-3 text-sm text-rose-300">{error}</p> : null}
      {item ? (
        <div className="mt-6 grid gap-3 border-t border-ink-line/70 pt-4">
          <p className="text-sm">
            {item.product_type} / {item.product_name} /{" "}
            <span className="font-mono text-barcode">{item.serial_number}</span>
          </p>
          <BarcodeText value={item.barcode} />
          <StatusPill status={item.status} />
          {item.status === "in_stock" ? (
            <div className="mt-2 flex flex-wrap gap-3">
              <button
                type="button"
                className="ghost-btn border-optic/50 text-optic"
                onClick={() => navigate(`/borrow/${encodeURIComponent(item.barcode)}`)}
              >
                借用
              </button>
              <button
                type="button"
                className="ghost-btn"
                onClick={() => navigate(`/resale/${encodeURIComponent(item.barcode)}`)}
              >
                转销
              </button>
            </div>
          ) : null}
        </div>
      ) : null}
    </Panel>
  );
}