import { LazyMotion, domAnimation, m } from "framer-motion";
import { useTranslation } from "react-i18next";
import { TextWithTags } from "~/components/ui/text-with-tags";
import { BorderGradientCard } from "~/components/ui/border-gradient-card";
import { GradientText } from "~/components/ui/gradient-text";
import { Coffee } from "lucide-react";

const snappyTransition = {
  type: "spring" as const,
  stiffness: 400,
  damping: 30,
};

export function SupportSection() {
  const { t } = useTranslation();

  return (
    <LazyMotion features={domAnimation} strict>
      <section id="donate" className="relative h-screen flex flex-col justify-center px-10 sm:px-16 snap-start snap-always">
        <div className="relative max-w-3xl mx-auto flex flex-col items-center gap-10">
          <m.div
            className="flex items-center gap-3"
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={snappyTransition}
          >
            <Coffee className="w-6 h-6 text-primary" />
            <h2 className="text-center text-2xl sm:text-3xl font-semibold">
              <GradientText from="var(--primary)" to="var(--accent)">
                {t('supportTitle')}
              </GradientText>
            </h2>
          </m.div>
          <m.p
            className="text-center max-w-2xl text-sm text-muted-foreground"
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ ...snappyTransition, delay: 0.1 }}
          >
            <TextWithTags content={t('supportDesc')} />
          </m.p>
          <m.a
            href="https://ko-fi.com/daichan132"
            target="_blank"
            rel="noopener noreferrer"
            className="block w-full max-w-2xl"
            initial={{ opacity: 0, y: 20, scale: 0.95 }}
            whileInView={{ opacity: 1, y: 0, scale: 1 }}
            viewport={{ once: true }}
            transition={{ ...snappyTransition, delay: 0.2 }}
            whileHover={{ y: -6, transition: { type: "spring", stiffness: 400, damping: 25 } }}
          >
            <BorderGradientCard
              borderRadius="1.5rem"
              containerClassName="shadow-xl shadow-black/5 hover:shadow-2xl transition-shadow duration-200"
              className="p-2"
            >
              <img
                src={`${import.meta.env.BASE_URL}daichan132-Sharable-Profile)-Horizontal.jpg`}
                alt={t('supportImgAlt')}
                className="w-full h-auto object-cover rounded-[calc(1.5rem-3px)]"
                loading="lazy"
                decoding="async"
              />
            </BorderGradientCard>
          </m.a>

          <m.p
            className="text-xs text-muted-foreground/50"
            initial={{ opacity: 0 }}
            whileInView={{ opacity: 1 }}
            viewport={{ once: true }}
            transition={{ ...snappyTransition, delay: 0.4 }}
          >
            © 2025 daichan132
          </m.p>
        </div>
      </section>
    </LazyMotion>
  );
}
