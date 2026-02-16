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
        className="fixed right-3 sm:right-4 top-1/2 -translate-y-1/2 z-50 flex flex-col items-center gap-3"
        aria-label="Page sections"
      >
        {sectionIds.map((id, index) => (
          <button
            key={id}
            onClick={() => scrollToSection(index)}
            className="relative flex items-center justify-center w-3 h-3 rounded-full"
            aria-label={`Go to section ${index + 1}`}
            aria-current={activeIndex === index ? "true" : undefined}
          >
            {/* Background dot — animates size and opacity */}
            <m.span
              className="absolute rounded-full bg-foreground/20"
              animate={{
                width: activeIndex === index ? 12 : 10,
                height: activeIndex === index ? 12 : 10,
                opacity: activeIndex === index ? 0 : 1,
              }}
              transition={{ type: "spring", stiffness: 400, damping: 30 }}
            />

            {/* Active pill indicator */}
            <m.span
              className="absolute rounded-full bg-primary"
              animate={{
                width: activeIndex === index ? 12 : 6,
                height: activeIndex === index ? 24 : 6,
                opacity: activeIndex === index ? 1 : 0,
                scale: activeIndex === index ? 1 : 0.5,
              }}
              transition={{ type: "spring", stiffness: 400, damping: 30 }}
            />

            {/* Hover ring */}
            <m.span
              className="absolute rounded-full border-2 border-primary/0 hover:border-primary/30"
              style={{ width: 18, height: 18 }}
              whileHover={{ borderColor: "var(--primary)", opacity: 0.3 }}
            />
          </button>
        ))}
      </nav>
    </LazyMotion>
  );
}
