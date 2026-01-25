import type { Route } from "./+types/home";
import { useEffect } from "react";
import { useTranslation } from "react-i18next";
import { GlowCursor, ThemeToggle } from "~/components/ui/theme";
import { LanguageSwitcher } from "~/components/ui/language-switcher";
import { HeroSection } from "~/components/hero-section";
import { FeatureSection } from "~/components/features-section";
import { SupportSection } from "~/components/support-section";
import { NoiseBackground } from "~/components/ui/noise-background";
import { ScrollIndicator } from "~/components/ui/scroll-indicator";

/* -------------------------------------------------------------------------- */
/*                                  meta                                      */
/* -------------------------------------------------------------------------- */
export const meta: Route.MetaFunction = () => {
  const { t } = useTranslation();
  return [
    { title: t('title') },
    {
      name: "description",
      content: t('description'),
    },
  ];
};

/* -------------------------------------------------------------------------- */
/*                                  page                                      */
/* -------------------------------------------------------------------------- */
export default function Index() {
  const { t } = useTranslation();

  useEffect(() => {
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      /* disable global animations if preferred */
    }
  }, []);

  return (
    <>
      <NoiseBackground />
      <GlowCursor />
      <ThemeToggle />
      <LanguageSwitcher />
      <ScrollIndicator />

      <main className="relative h-screen overflow-y-auto snap-y snap-mandatory hide-scrollbar">
        <HeroSection />
        <FeatureSection />
        <SupportSection />
      </main>
    </>
  );
}
