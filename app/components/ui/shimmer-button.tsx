import { cn } from "~/lib/utils";
import type { ReactNode, AnchorHTMLAttributes } from "react";

interface ShimmerButtonProps extends AnchorHTMLAttributes<HTMLAnchorElement> {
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
    <a
      className={cn(
        "group relative inline-flex h-12 items-center justify-center gap-2.5 overflow-hidden rounded-full px-6 font-medium text-primary-foreground transition-all duration-300 hover:shadow-xl hover:shadow-primary/25 hover:scale-[1.02] active:scale-95 focus:outline-none focus:ring-2 focus:ring-primary focus:ring-offset-2",
        className
      )}
      style={{ background }}
      {...props}
    >
      {/* Shimmer effect */}
      <div className="absolute inset-0 overflow-hidden rounded-full">
        <div
          className="absolute inset-0 animate-shimmer"
          style={{
            background: `linear-gradient(90deg, transparent 0%, ${shimmerColor} 50%, transparent 100%)`,
            backgroundSize: "200% 100%",
          }}
        />
      </div>

      {/* Glow effect on hover */}
      <div className="absolute inset-0 rounded-full bg-white/10 opacity-0 transition-opacity duration-300 group-hover:opacity-100" />

      {/* Border glow */}
      <div className="absolute inset-0 rounded-full border border-white/20" />

      <span className="relative z-10 flex items-center gap-2.5">{children}</span>
    </a>
  );
}
