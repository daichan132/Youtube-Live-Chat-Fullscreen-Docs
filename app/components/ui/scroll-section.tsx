import { useRef, type ReactNode } from "react";
import { LazyMotion, domAnimation, m, useScroll, useTransform } from "framer-motion";

interface ScrollSectionProps {
  children: ReactNode;
  className?: string;
  id?: string;
  direction?: "up" | "left" | "right";
}

export function ScrollSection({
  children,
  className = "",
  id,
  direction = "up",
}: ScrollSectionProps) {
  const sectionRef = useRef<HTMLElement>(null);

  const { scrollYProgress } = useScroll({
    target: sectionRef,
    offset: ["start end", "end start"],
  });

  // セクションがビューポートに入る時のアニメーション
  const getTransformX = () => {
    switch (direction) {
      case "left":
        return useTransform(scrollYProgress, [0, 0.3, 0.7, 1], ["-100%", "0%", "0%", "100%"]);
      case "right":
        return useTransform(scrollYProgress, [0, 0.3, 0.7, 1], ["100%", "0%", "0%", "-100%"]);
      default:
        return useTransform(scrollYProgress, [0, 1], ["0%", "0%"]);
    }
  };

  const y = useTransform(
    scrollYProgress,
    [0, 0.3, 0.7, 1],
    direction === "up" ? ["80px", "0px", "0px", "-80px"] : ["0px", "0px", "0px", "0px"]
  );

  const opacity = useTransform(scrollYProgress, [0, 0.2, 0.8, 1], [0, 1, 1, 0]);
  const scale = useTransform(scrollYProgress, [0, 0.3, 0.7, 1], [0.9, 1, 1, 0.9]);
  const x = getTransformX();

  return (
    <LazyMotion features={domAnimation} strict>
      <section
        ref={sectionRef}
        id={id}
        className={`relative h-screen snap-start snap-always overflow-hidden ${className}`}
      >
        <m.div
          className="h-full w-full flex flex-col justify-center"
          style={{ x, y, opacity, scale }}
        >
          {children}
        </m.div>
      </section>
    </LazyMotion>
  );
}
