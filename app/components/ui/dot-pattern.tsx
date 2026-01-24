import { cn } from "~/lib/utils";

interface DotPatternProps {
  className?: string;
  size?: number;
  radius?: number;
}

export function DotPattern({
  className,
  size = 24,
  radius = 2,
}: DotPatternProps) {
  const id = `dot-pattern-${Math.random().toString(36).slice(2, 9)}`;

  return (
    <svg
      aria-hidden="true"
      className={cn(
        "pointer-events-none absolute inset-0 h-full w-full fill-neutral-400/30",
        className
      )}
    >
      <defs>
        <pattern
          id={id}
          width={size}
          height={size}
          patternUnits="userSpaceOnUse"
        >
          <circle cx={size / 2} cy={size / 2} r={radius} />
        </pattern>
      </defs>
      <rect width="100%" height="100%" fill={`url(#${id})`} />
    </svg>
  );
}
