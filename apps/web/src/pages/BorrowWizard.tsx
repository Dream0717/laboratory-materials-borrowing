import { useState, type FormEvent } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { api } from "../api/client";

type Deposit = {
  id: number;
  amount: number | null;
  paid_at: string;
  order_no: string;
  merchant_order_no: string;
  payee_name: string;
  product_desc: string;
  pay_method: string;
  status: string;
};

type Borrow = {
  id: number;
  status: string;
  deposit: Deposit | null;
};

export default function BorrowWizard() {
  const { barcode = "" } = useParams();
  const navigate = useNavigate();
  const [dueDate, setDueDate] = useState("");
  const [borrow, setBorrow] = useState<Borrow | null>(null);
  const [deposit, setDeposit] = useState<Deposit | null>(null);
  const [error, setError] = useState("");
  const [file, setFile] = useState<File | null>(null);

  async function startBorrow(e: FormEvent) {
    e.preventDefault();
    setError("");
    try {
      const data = await api<Borrow>("/api/borrows", {
        method: "POST",
        body: JSON.stringify({ barcode, due_date: dueDate }),
      });
      setBorrow(data);
      setDeposit(data.deposit);
    } catch (err) {
      setError(err instanceof Error ? err.message : "失败");
    }
  }

  async function uploadShot(e: FormEvent) {
    e.preventDefault();
    if (!borrow || !file) return;
    setError("");
    const body = new FormData();
    body.append("file", file);
    try {
      const data = await api<Deposit>(`/api/borrows/${borrow.id}/deposit/screenshot`, {
        method: "POST",
        body,
      });
      setDeposit(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "上传失败");
    }
  }

  async function saveFields(e: FormEvent) {
    e.preventDefault();
    if (!borrow || !deposit) return;
    setError("");
    try {
      const data = await api<Deposit>(`/api/borrows/${borrow.id}/deposit`, {
        method: "PUT",
        body: JSON.stringify({
          amount: deposit.amount,
          paid_at: deposit.paid_at,
          order_no: deposit.order_no,
          merchant_order_no: deposit.merchant_order_no,
          payee_name: deposit.payee_name,
          product_desc: deposit.product_desc,
          pay_method: deposit.pay_method,
        }),
      });
      setDeposit(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "保存失败");
    }
  }

  async function confirm() {
    if (!borrow) return;
    setError("");
    try {
      const data = await api<Deposit>(`/api/borrows/${borrow.id}/deposit/confirm`, { method: "POST" });
      setDeposit(data);
      navigate("/mine");
    } catch (err) {
      setError(err instanceof Error ? err.message : "提交失败");
    }
  }

  if (!borrow) {
    return (
      <form className="panel form" onSubmit={startBorrow}>
        <h1>借用</h1>
        <p className="muted">{barcode}</p>
        <label>
          应还日期
          <input type="date" value={dueDate} onChange={(e) => setDueDate(e.target.value)} required />
        </label>
        {error ? <p className="error">{error}</p> : null}
        <button type="submit">下一步</button>
      </form>
    );
  }

  return (
    <section className="panel stack">
      <h1>押金</h1>
      <img className="qr" src="/api/config/alipay-qr" alt="支付宝收款码" />
      <form className="form" onSubmit={uploadShot}>
        <label>
          付款截图
          <input type="file" accept="image/*" onChange={(e) => setFile(e.target.files?.[0] ?? null)} />
        </label>
        <button type="submit">识别</button>
      </form>
      {deposit ? (
        <form className="form" onSubmit={saveFields}>
          <label>
            金额（分）
            <input
              type="number"
              value={deposit.amount ?? ""}
              onChange={(e) =>
                setDeposit({ ...deposit, amount: e.target.value ? Number(e.target.value) : null })
              }
            />
          </label>
          <label>
            支付时间
            <input
              value={deposit.paid_at}
              onChange={(e) => setDeposit({ ...deposit, paid_at: e.target.value })}
            />
          </label>
          <label>
            订单号
            <input
              value={deposit.order_no}
              onChange={(e) => setDeposit({ ...deposit, order_no: e.target.value })}
            />
          </label>
          <label>
            商家订单号
            <input
              value={deposit.merchant_order_no}
              onChange={(e) => setDeposit({ ...deposit, merchant_order_no: e.target.value })}
            />
          </label>
          <label>
            收款方
            <input
              value={deposit.payee_name}
              onChange={(e) => setDeposit({ ...deposit, payee_name: e.target.value })}
            />
          </label>
          <button type="submit">保存</button>
          <button type="button" onClick={() => void confirm()}>
            确认提交
          </button>
        </form>
      ) : null}
      {error ? <p className="error">{error}</p> : null}
    </section>
  );
}