import { cn } from "~/lib/utils";

interface GridPatternProps {
  className?: string;
  width?: number;
  height?: number;
  strokeDasharray?: string;
  squares?: [number, number][];
}

export function GridPattern({
  className,
  width = 40,
  height = 40,
  strokeDasharray = "0",
  squares,
}: GridPatternProps) {
  const id = `grid-pattern-${Math.random().toString(36).slice(2, 9)}`;

  return (
    <svg
      aria-hidden="true"
      className={cn(
        "pointer-events-none absolute inset-0 h-full w-full stroke-muted-foreground/20",
        className
      )}
    >
      <defs>
        <pattern
          id={id}
          width={width}
          height={height}
          patternUnits="userSpaceOnUse"
        >
          <path
            d={`M ${width} 0 L 0 0 0 ${height}`}
            fill="none"
            strokeDasharray={strokeDasharray}
            strokeWidth="1"
          />
        </pattern>
      </defs>
      <rect width="100%" height="100%" fill={`url(#${id})`} />
      {squares && (
        <svg className="overflow-visible">
          {squares.map(([x, y], index) => (
            <rect
              key={`${x}-${y}-${index}`}
              width={width - 1}
              height={height - 1}
              x={x * width + 1}
              y={y * height + 1}
              className="fill-primary/10 stroke-primary/20 transition-colors duration-500"
              strokeWidth="1"
            />
          ))}
        </svg>
      )}
    </svg>
  );
}
