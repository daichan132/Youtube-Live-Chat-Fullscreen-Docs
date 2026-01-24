import { LazyMotion, domAnimation, m } from "framer-motion";
import { useTranslation } from "react-i18next";
import { HeroButtons } from "~/components/ui/cta-button";
import { TextWithTags } from "~/components/ui/text-with-tags";
import { ScrollSection } from "~/components/ui/scroll-section";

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
    <ScrollSection className="px-6 sm:px-10" direction="up">
      <LazyMotion features={domAnimation} strict>
        <div className="relative z-10 flex flex-col items-center max-w-4xl mx-auto">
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
      </LazyMotion>
    </ScrollSection>
  );
}