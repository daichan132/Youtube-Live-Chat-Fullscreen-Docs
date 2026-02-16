import { cn } from "~/lib/utils";
import type { ReactNode } from "react";

interface BorderGradientCardProps {
  children: ReactNode;
  className?: string;
  containerClassName?: string;
  borderRadius?: string;
}

export function BorderGradientCard({
  children,
  className,
  containerClassName,
  borderRadius = "1rem",
}: BorderGradientCardProps) {
  return (
    <div
      className={cn("relative p-[1px] overflow-hidden", containerClassName)}
      style={{ borderRadius }}
    >
      <div
        className="absolute inset-0 opacity-50 animate-rotate-gradient"
        style={{
          borderRadius,
          background: "conic-gradient(from var(--gradient-angle), var(--primary), var(--accent), var(--primary))",
        }}
      />
      <div
        className={cn("relative bg-card", className)}
        style={{ borderRadius: `calc(${borderRadius} - 1px)` }}
      >
        {children}
      </div>
    </div>
  );
}
