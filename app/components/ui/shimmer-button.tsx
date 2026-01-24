import { cn } from "~/lib/utils";
import type { ButtonHTMLAttributes, ReactNode } from "react";

interface ShimmerButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  children: ReactNode;
  className?: string;
  shimmerColor?: string;
  background?: string;
}

export function ShimmerButton({
  children,
  className,
  shimmerColor = "rgba(255, 255, 255, 0.3)",
  background = "var(--primary)",
  ...props
}: ShimmerButtonProps) {
  return (
    <button
      className={cn(
        "group relative inline-flex h-12 items-center justify-center gap-2 overflow-hidden rounded-lg px-6 font-medium text-primary-foreground transition-all duration-300 hover:shadow-xl hover:shadow-primary/25 hover:scale-[1.02] active:scale-95",
        className
      )}
      style={{ background }}
      {...props}
    >
      {/* Shimmer effect */}
      <div className="absolute inset-0 overflow-hidden rounded-lg">
        <div
          className="absolute inset-0 animate-shimmer"
          style={{
            background: `linear-gradient(90deg, transparent 0%, ${shimmerColor} 50%, transparent 100%)`,
            backgroundSize: "200% 100%",
          }}
        />
      </div>

      {/* Glow effect on hover */}
      <div className="absolute inset-0 rounded-lg bg-white/10 opacity-0 transition-opacity duration-300 group-hover:opacity-100" />

      {/* Border glow */}
      <div className="absolute inset-0 rounded-lg border border-white/20" />

      <span className="relative z-10 flex items-center gap-2">{children}</span>
    </button>
  );
}
