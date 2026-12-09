import { useState, type FormEvent } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { api } from "../api/client";
import { BarcodeText } from "../components/ui/BarcodeText";
import { DissolveUploader } from "../components/ui/DissolveUploader";
import { Field, TextInput } from "../components/ui/Field";
import { LiquidButton } from "../components/ui/LiquidButton";
import { Panel } from "../components/ui/Panel";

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

  async function startBorrow() {
    setError("");
    try {
      const data = await api<Borrow>("/api/borrows", {
        method: "POST",
        body: JSON.stringify({ barcode, due_date: dueDate }),
      });
      setBorrow(data);
      setDeposit(data.deposit);
    } catch (err) {
      setError(err instanceof Error ? err.message : "??");
    }
  }

  async function uploadShot(files: File[]) {
    if (!borrow || !files[0]) return;
    setError("");
    const body = new FormData();
    body.append("file", files[0]);
    try {
      const data = await api<Deposit>(`/api/borrows/${borrow.id}/deposit/screenshot`, {
        method: "POST",
        body,
      });
      setDeposit(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "????");
    }
  }

  async function saveFields() {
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
      setError(err instanceof Error ? err.message : "????");
    }
  }

  async function confirm() {
    if (!borrow) return;
    setError("");
    try {
      await saveFields();
      const data = await api<Deposit>(`/api/borrows/${borrow.id}/deposit/confirm`, {
        method: "POST",
      });
      setDeposit(data);
      navigate("/mine");
    } catch (err) {
      setError(err instanceof Error ? err.message : "????");
    }
  }

  if (!borrow) {
    return (
      <Panel title="??">
        <BarcodeText value={barcode} />
        <form
          className="mt-4 grid gap-4"
          onSubmit={(e: FormEvent) => {
            e.preventDefault();
            void startBorrow();
          }}
        >
          <Field label="????">
            <TextInput
              type="date"
              value={dueDate}
              onChange={(e) => setDueDate(e.target.value)}
              required
            />
          </Field>
          {error ? <p className="text-sm text-rose-600">{error}</p> : null}
          <button type="submit" className="sr-only">
            ???
          </button>
        </form>
        <div className="mt-3">
          <LiquidButton label="???" onClick={() => void startBorrow()} />
        </div>
      </Panel>
    );
  }

  return (
    <Panel title="??">
      <img
        className="mb-4 w-full max-w-xs rounded-panel border border-ink-line bg-white p-2 shadow-sm"
        src="/api/config/alipay-qr"
        alt="??????"
      />
      <p className="mb-2 text-sm text-ink-mute">????</p>
      <DissolveUploader onFiles={(files) => void uploadShot(files)} accept="image/*" />
      {deposit ? (
        <div className="mt-5 grid gap-3">
          <Field label="?????">
            <TextInput
              type="number"
              value={deposit.amount ?? ""}
              onChange={(e) =>
                setDeposit({
                  ...deposit,
                  amount: e.target.value ? Number(e.target.value) : null,
                })
              }
            />
          </Field>
          <Field label="????">
            <TextInput
              value={deposit.paid_at}
              onChange={(e) => setDeposit({ ...deposit, paid_at: e.target.value })}
            />
          </Field>
          <Field label="???">
            <TextInput
              value={deposit.order_no}
              onChange={(e) => setDeposit({ ...deposit, order_no: e.target.value })}
              className="font-mono"
            />
          </Field>
          <Field label="?????">
            <TextInput
              value={deposit.merchant_order_no}
              onChange={(e) => setDeposit({ ...deposit, merchant_order_no: e.target.value })}
              className="font-mono"
            />
          </Field>
          <Field label="???">
            <TextInput
              value={deposit.payee_name}
              onChange={(e) => setDeposit({ ...deposit, payee_name: e.target.value })}
            />
          </Field>
          <div className="flex flex-wrap gap-3 pt-2">
            <button type="button" className="ghost-btn" onClick={() => void saveFields()}>
              ??
            </button>
          </div>
          <div className="pt-1">
            <LiquidButton label="????" onClick={() => void confirm()} />
          </div>
        </div>
      ) : null}
      {error ? <p className="mt-3 text-sm text-rose-600">{error}</p> : null}
    </Panel>
  );
}
