import { LazyMotion, domAnimation, m } from "framer-motion";
import { useTranslation } from "react-i18next";
import { HeroButtons } from "~/components/ui/cta-button";
import { TextWithTags } from "~/components/ui/text-with-tags";

const snappyTransition = {
  type: "spring",
  stiffness: 400,
  damping: 30,
};

const fadeInUp = {
  hidden: { opacity: 0, y: 20 },
  visible: (i: number) => ({
    opacity: 1,
    y: 0,
    transition: {
      ...snappyTransition,
      delay: i * 0.1,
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
            variants={fadeInUp}
          >
            <h1 className="text-center text-3xl sm:text-5xl lg:text-6xl font-display tracking-tight text-foreground">
              {t('heroTitle')}
            </h1>
          </m.div>

          <m.p
            className="max-w-2xl text-center text-sm sm:text-base text-muted-foreground mb-12"
            initial="hidden"
            animate="visible"
            custom={1}
            variants={fadeInUp}
          >
            <TextWithTags content={t('heroDesc')} />
          </m.p>

          <m.div
            initial="hidden"
            animate="visible"
            custom={2}
            variants={fadeInUp}
          >
            <HeroButtons />
          </m.div>
        </div>
      </section>
    </LazyMotion>
  );
}