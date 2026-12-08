import type { MotionOptions, MotionController } from "./motion-runtime";
export type LiquidGlassNavigationOptions = MotionOptions & { menu?: "product" | "resources" | "company" | null; paused?: boolean; onMenuChange?: (menu: "product" | "resources" | "company" | null) => void; onAction?: (menu: "product" | "resources" | "company", label: string) => void };
export function mountLiquidGlassNavigation(target: HTMLElement, options?: LiquidGlassNavigationOptions): Omit<MotionController, "update"> & { update(options: LiquidGlassNavigationOptions): void };
