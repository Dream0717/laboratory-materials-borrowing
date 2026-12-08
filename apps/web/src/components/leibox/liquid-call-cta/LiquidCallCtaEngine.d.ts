import type { MotionOptions, MotionController } from "./motion-runtime";
export type LiquidCallCtaOptions = MotionOptions & { label?: string; disabled?: boolean; onAction?: (action: "book" | "highlights" | "profile") => void };
export function mountLiquidCallCta(target: HTMLElement, options?: LiquidCallCtaOptions): Omit<MotionController, "update"> & { update(options: LiquidCallCtaOptions): void };
