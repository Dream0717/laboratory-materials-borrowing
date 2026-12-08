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
    <section className={`glass-panel p-5 md:p-6 ${className}`}>
      {title ? <h1 className="mb-4 text-xl font-semibold tracking-wide text-ink-text">{title}</h1> : null}
      {children}
    </section>
  );
}