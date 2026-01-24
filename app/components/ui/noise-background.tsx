import { cn } from "~/lib/utils";
import { DotPattern } from "./dot-pattern";

interface NoiseBackgroundProps {
  className?: string;
}

export function NoiseBackground({ className }: NoiseBackgroundProps) {
  return (
    <div className={cn("fixed inset-0 pointer-events-none -z-10", className)}>
      {/* Dot Pattern */}
      <DotPattern
        className="[mask-image:radial-gradient(ellipse_at_center,white,transparent_70%)] fill-neutral-400/40 dark:fill-neutral-500/30"
        size={16}
        radius={1}
      />

      {/* Subtle colored accents */}
      <div className="absolute top-0 left-1/4 w-[400px] h-[400px] bg-primary rounded-full opacity-10 blur-[150px]" />
      <div className="absolute bottom-1/3 right-0 w-[300px] h-[300px] bg-primary rounded-full opacity-5 blur-[120px]" />

      {/* Noise overlay */}
      <svg className="absolute inset-0 w-full h-full opacity-[0.015] dark:opacity-[0.03]">
        <filter id="noise">
          <feTurbulence
            type="fractalNoise"
            baseFrequency="0.8"
            numOctaves="4"
            stitchTiles="stitch"
          />
        </filter>
        <rect width="100%" height="100%" filter="url(#noise)" />
      </svg>
    </div>
  );
}
