export function BarcodeText({ value, className = "" }: { value: string; className?: string }) {
  return (
    <code
      className={`inline-block rounded-md bg-barcode-soft px-2 py-1 font-mono text-sm text-barcode ${className}`}
    >
      {value}
    </code>
  );
}