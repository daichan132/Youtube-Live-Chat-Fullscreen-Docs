import { cn } from "~/lib/utils";

interface AuroraBackgroundProps {
  className?: string;
}

export function AuroraBackground({ className }: AuroraBackgroundProps) {
  return (
    <div className={cn("absolute inset-0 overflow-hidden", className)}>
      {/* Primary aurora */}
      <div
        className="absolute -top-1/2 -left-1/4 w-[80%] h-[80%] rounded-full opacity-30 blur-3xl animate-aurora-1"
        style={{
          background: "linear-gradient(135deg, var(--primary) 0%, transparent 60%)",
        }}
      />
      {/* Secondary aurora */}
      <div
        className="absolute -bottom-1/4 -right-1/4 w-[60%] h-[60%] rounded-full opacity-20 blur-3xl animate-aurora-2"
        style={{
          background: "linear-gradient(225deg, var(--accent) 0%, transparent 60%)",
        }}
      />
      {/* Accent aurora */}
      <div
        className="absolute top-1/4 right-1/4 w-[40%] h-[40%] rounded-full opacity-15 blur-3xl animate-aurora-3"
        style={{
          background: "linear-gradient(180deg, var(--primary) 0%, var(--accent) 50%, transparent 100%)",
        }}
      />
    </div>
  );
}
