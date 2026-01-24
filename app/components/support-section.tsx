import { LazyMotion, domAnimation, m } from "framer-motion";
import { useTranslation } from "react-i18next";
import { TextWithTags } from "~/components/ui/text-with-tags";
import { ScrollSection } from "~/components/ui/scroll-section";

const snappyTransition = {
  type: "spring",
  stiffness: 400,
  damping: 30,
};

export function SupportSection() {
  const { t } = useTranslation();

  return (
    <ScrollSection id="donate" className="px-6 sm:px-10" direction="right">
      <LazyMotion features={domAnimation} strict>
        <div className="relative max-w-3xl mx-auto flex flex-col items-center gap-10">
          <m.h2
            className="text-center text-2xl sm:text-3xl font-semibold"
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={snappyTransition}
          >
            {t('supportTitle')}
          </m.h2>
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
            className="block w-full max-w-2xl p-2 rounded-3xl bg-white/40 dark:bg-white/5 backdrop-blur-2xl border border-white/50 dark:border-white/10 shadow-xl shadow-black/5 hover:shadow-2xl hover:bg-white/60 dark:hover:bg-white/10 transition-all duration-200"
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ ...snappyTransition, delay: 0.2 }}
            whileHover={{ y: -6, transition: { type: "spring", stiffness: 400, damping: 25 } }}
          >
            <img
              src={`${import.meta.env.BASE_URL}daichan132-Sharable-Profile)-Horizontal.jpg`}
              alt={t('supportImgAlt')}
              className="w-full h-auto object-cover rounded-2xl"
              loading="lazy"
              decoding="async"
            />
          </m.a>
        </div>
      </LazyMotion>
    </ScrollSection>
  );
}