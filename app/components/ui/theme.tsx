import { useEffect, useState } from "react";
import { Sun, Moon } from "lucide-react";
import { LazyMotion, domAnimation, m, AnimatePresence } from "framer-motion";

export function GlowCursor() {
  return null;
}

export function ThemeToggle() {
  const [theme, setTheme] = useState<"light" | "dark">(() => {
    if (typeof window !== "undefined") {
      return (localStorage.getItem("theme") as "light" | "dark") || "light";
    }
    return "light";
  });

  useEffect(() => {
    const root = window.document.documentElement;
    if (theme === "dark") {
      root.classList.add("dark");
    } else {
      root.classList.remove("dark");
    }
    localStorage.setItem("theme", theme);
  }, [theme]);

  const toggle = () => setTheme((prev) => (prev === "light" ? "dark" : "light"));

  return (
    <LazyMotion features={domAnimation} strict>
      <button
        onClick={toggle}
        aria-label="Toggle theme"
        className="fixed top-6 right-6 z-[10002] w-11 h-11 rounded-full bg-white/40 dark:bg-white/10 backdrop-blur-2xl border border-white/50 dark:border-white/20 shadow-lg shadow-black/5 flex items-center justify-center hover:bg-white/60 dark:hover:bg-white/20 hover:shadow-xl active:scale-95 focus:outline-none focus:ring-2 focus:ring-primary focus:ring-offset-2 transition-all duration-150 cursor-pointer group"
      >
        <AnimatePresence mode="wait" initial={false}>
          {theme === "dark" ? (
            <m.div
              key="sun"
              initial={{ rotate: -90, opacity: 0, scale: 0.5 }}
              animate={{ rotate: 0, opacity: 1, scale: 1 }}
              exit={{ rotate: 90, opacity: 0, scale: 0.5 }}
              transition={{ duration: 0.2 }}
            >
              <Sun className="w-4 h-4 text-foreground group-hover:text-primary transition-colors" />
            </m.div>
          ) : (
            <m.div
              key="moon"
              initial={{ rotate: 90, opacity: 0, scale: 0.5 }}
              animate={{ rotate: 0, opacity: 1, scale: 1 }}
              exit={{ rotate: -90, opacity: 0, scale: 0.5 }}
              transition={{ duration: 0.2 }}
            >
              <Moon className="w-4 h-4 text-foreground group-hover:text-primary transition-colors" />
            </m.div>
          )}
        </AnimatePresence>
      </button>
    </LazyMotion>
  );
}
