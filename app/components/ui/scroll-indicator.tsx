import { useState, useEffect } from "react";
import { LazyMotion, domAnimation, m } from "framer-motion";

const sectionIds = ["hero", "features", "donate"];

export function ScrollIndicator() {
  const [activeIndex, setActiveIndex] = useState(0);

  useEffect(() => {
    const sections = sectionIds.map((id) => document.getElementById(id));

    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            const index = sectionIds.indexOf(entry.target.id);
            if (index !== -1) {
              setActiveIndex(index);
            }
          }
        });
      },
      { threshold: 0.5 }
    );

    sections.forEach((section) => {
      if (section) observer.observe(section);
    });

    return () => observer.disconnect();
  }, []);

  const scrollToSection = (index: number) => {
    const section = document.getElementById(sectionIds[index]);
    section?.scrollIntoView({ behavior: "smooth" });
  };

  return (
    <LazyMotion features={domAnimation} strict>
      <nav
        className="fixed right-3 sm:right-4 top-1/2 -translate-y-1/2 z-50 flex flex-col gap-3"
        aria-label="Page sections"
      >
        {sectionIds.map((id, index) => (
          <button
            key={id}
            onClick={() => scrollToSection(index)}
            className="relative w-2.5 h-2.5 rounded-full bg-foreground/20 hover:bg-foreground/40 transition-colors duration-200"
            aria-label={`Go to section ${index + 1}`}
            aria-current={activeIndex === index ? "true" : undefined}
          >
            {activeIndex === index && (
              <m.span
                layoutId="activeIndicator"
                className="absolute inset-0 rounded-full bg-foreground"
                transition={{ type: "spring", stiffness: 400, damping: 30 }}
              />
            )}
          </button>
        ))}
      </nav>
    </LazyMotion>
  );
}
