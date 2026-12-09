import type { ReactNode } from "react";

export function Panel({
  title,
  children,
  className = "",
}: {
  title?: string;
  children: ReactNode;
  className?: string;
}) {
  return (
    <section className={`glass-panel p-5 md:p-7 ${className}`}>
      {title ? (
        <h1 className="mb-5 text-xl font-semibold tracking-[0.04em] text-ink-text">{title}</h1>
      ) : null}
      {children}
    </section>
  );
}