import { LazyMotion, domAnimation, m } from "framer-motion";
import { useTranslation } from "react-i18next";
import { HeroButtons } from "~/components/ui/cta-button";
import { TextWithTags } from "~/components/ui/text-with-tags";
import { GradientText } from "~/components/ui/gradient-text";

const fadeUpScale = {
  hidden: { opacity: 0, y: 30, scale: 0.95 },
  visible: (i: number) => ({
    opacity: 1,
    y: 0,
    scale: 1,
    transition: {
      delay: i * 0.15,
      type: "spring" as const,
      stiffness: 300,
      damping: 25,
    },
  }),
};

export function HeroSection() {
  const { t } = useTranslation();

  return (
    <LazyMotion features={domAnimation} strict>
      <section id="hero" className="relative h-screen flex flex-col justify-center items-center px-10 sm:px-16 pt-16 snap-start snap-always">

        <div className="relative z-10 flex flex-col items-center max-w-4xl">
          <m.div
            className="mb-8"
            initial="hidden"
            animate="visible"
            custom={0}
            variants={fadeUpScale}
          >
            <h1 className="text-center text-4xl sm:text-6xl lg:text-7xl font-display tracking-tight text-foreground">
              <GradientText
                from="var(--primary)"
                to="var(--accent)"
                className="font-display"
              >
                {t('heroTitle')}
              </GradientText>
            </h1>
          </m.div>

          <m.p
            className="max-w-2xl text-center text-xs sm:text-sm lg:text-base text-muted-foreground mb-12"
            initial="hidden"
            animate="visible"
            custom={1}
            variants={fadeUpScale}
          >
            <TextWithTags content={t('heroDesc')} />
          </m.p>

          <m.div
            initial="hidden"
            animate="visible"
            custom={2}
            variants={fadeUpScale}
          >
            <HeroButtons />
          </m.div>
        </div>
      </section>
    </LazyMotion>
  );
}
