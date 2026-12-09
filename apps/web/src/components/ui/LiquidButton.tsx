import { useMemo } from "react";
import { LiquidCallCta } from "../leibox/liquid-call-cta/LiquidCallCta";

/** LeiBox liquid CTA — primary action maps to onAction("book"). */
export function LiquidButton({
  label,
  onClick,
  disabled,
  height = 96,
}: {
  label: string;
  onClick?: () => void;
  disabled?: boolean;
  height?: number;
}) {
  const options = useMemo(
    () => ({
      label,
      disabled: Boolean(disabled),
      height,
      onAction: (action: "book" | "highlights" | "profile") => {
        if (action === "book" && !disabled) onClick?.();
      },
    }),
    [label, disabled, height, onClick],
  );

  return (
    <div className="glass-stage w-full max-w-md overflow-hidden">
      <LiquidCallCta options={options} className="relative z-[1] w-full" />
    </div>
  );
}