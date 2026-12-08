const tone: Record<string, string> = {
  in_stock: "bg-optic-soft text-optic",
  pending_borrow: "bg-barcode-soft text-barcode",
  pending_resale: "bg-barcode-soft text-barcode",
  borrowed: "bg-sky-500/15 text-sky-300",
  resold: "bg-violet-500/15 text-violet-300",
  pending_approval: "bg-barcode-soft text-barcode",
  submitted: "bg-barcode-soft text-barcode",
  approved: "bg-optic-soft text-optic",
  rejected: "bg-rose-500/15 text-rose-300",
  active: "bg-optic-soft text-optic",
  new: "bg-barcode-soft text-barcode",
};

export function StatusPill({ status }: { status: string }) {
  return (
    <span
      className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-medium ${
        tone[status] ?? "bg-ink-line/60 text-ink-mute"
      }`}
    >
      {status}
    </span>
  );
}