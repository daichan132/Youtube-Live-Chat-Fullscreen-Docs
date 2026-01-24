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
        className="absolute inset-0 bg-gradient-to-r from-primary via-accent to-primary opacity-50"
        style={{ borderRadius }}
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
