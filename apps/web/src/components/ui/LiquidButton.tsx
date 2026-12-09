/** 玻璃折射高光主按钮（CSS 特效，非 LeiBox 整组件） */
export function LiquidButton({
  label,
  onClick,
  disabled,
  type = "button",
}: {
  label: string;
  onClick?: () => void;
  disabled?: boolean;
  type?: "button" | "submit";
  /** @deprecated 保留兼容，已不再使用 */
  height?: number;
}) {
  return (
    <button
      type={type}
      className="glass-btn-primary"
      disabled={disabled}
      onClick={onClick}
    >
      {label}
    </button>
  );
}