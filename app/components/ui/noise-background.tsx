import { cn } from "~/lib/utils";
import { AuroraBackground } from "./aurora-background";
import { GridPattern } from "./grid-pattern";

interface NoiseBackgroundProps {
  className?: string;
}

export function NoiseBackground({ className }: NoiseBackgroundProps) {
  return (
    <div className={cn("fixed inset-0 pointer-events-none -z-10", className)}>
      {/* Aurora background with animated drifting blobs */}
      <AuroraBackground />

      {/* Grid pattern overlay */}
      <GridPattern
        className="[mask-image:radial-gradient(ellipse_at_center,white,transparent_70%)] stroke-muted-foreground/10"
        width={48}
        height={48}
      />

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

      {/* Vignette overlay */}
      <div
        className="absolute inset-0"
        style={{
          background: "radial-gradient(ellipse at center, transparent 50%, rgba(0,0,0,0.15) 100%)",
        }}
      />
    </div>
  );
}
