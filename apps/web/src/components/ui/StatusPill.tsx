const tone: Record<string, string> = {
  in_stock: "bg-optic-soft text-optic-dim",
  pending_borrow: "bg-barcode-soft text-barcode",
  pending_resale: "bg-barcode-soft text-barcode",
  borrowed: "bg-sky-100 text-sky-700",
  resold: "bg-violet-100 text-violet-700",
  pending_approval: "bg-amber-100 text-amber-800",
  submitted: "bg-amber-100 text-amber-800",
  approved: "bg-optic-soft text-optic-dim",
  rejected: "bg-rose-100 text-rose-700",
  active: "bg-optic-soft text-optic-dim",
  new: "bg-amber-100 text-amber-800",
};

export function StatusPill({ status }: { status: string }) {
  return (
    <span
      className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-medium ${
        tone[status] ?? "bg-slate-100 text-slate-600"
      }`}
    >
      {status}
    </span>
  );
}