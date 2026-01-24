import { LazyMotion, domAnimation, m } from "framer-motion";
import { FaComments, FaEdit, FaArrowsAlt } from "react-icons/fa";
import { useTranslation } from "react-i18next";
import { ScrollSection } from "~/components/ui/scroll-section";

const snappyTransition = {
  type: "spring",
  stiffness: 400,
  damping: 30,
};

const cardVariants = {
  hidden: { opacity: 0, y: 30 },
  visible: (i: number) => ({
    opacity: 1,
    y: 0,
    transition: {
      ...snappyTransition,
      delay: i * 0.1,
    },
  }),
};

interface FeatureCardProps {
  icon: React.ReactNode;
  title: string;
  desc: string;
  index: number;
}

export function FeatureCard({ icon, title, desc, index }: FeatureCardProps) {
  return (
    <m.article
      custom={index}
      variants={cardVariants}
      initial="hidden"
      whileInView="visible"
      viewport={{ once: true, amount: 0.3 }}
      whileHover={{ y: -6, transition: { type: "spring", stiffness: 400, damping: 25 } }}
      tabIndex={0}
      className="group relative p-8 rounded-3xl bg-white/40 dark:bg-white/5 backdrop-blur-2xl border border-white/50 dark:border-white/10 shadow-xl shadow-black/5 hover:shadow-2xl hover:bg-white/60 dark:hover:bg-white/10 transition-all duration-200 focus-within:ring-2 focus-within:ring-primary focus-within:ring-offset-2 overflow-hidden"
    >
      {/* Inner highlight */}
      <div className="absolute inset-0 rounded-3xl bg-white/20 dark:bg-white/5 pointer-events-none" style={{ mask: 'linear-gradient(180deg, white 0%, transparent 50%)' }} />

      <div className="relative z-10">
        <div className="w-12 h-12 mb-5 rounded-2xl bg-primary flex items-center justify-center text-xl text-primary-foreground">
          {icon}
        </div>
        <h3 className="font-semibold text-base text-card-foreground mb-2">
          {title}
        </h3>
        <p className="text-sm text-muted-foreground leading-relaxed">
          {desc}
        </p>
      </div>
    </m.article>
  );
}

export function FeatureSection() {
  const { t } = useTranslation();

  const features = t('features', { returnObjects: true }) as Array<{
    icon: string;
    title: string;
    desc: string;
  }>;

  const featureItems = features.map((f) => ({
    ...f,
    icon:
      f.icon === "FaComments"
        ? <FaComments />
        : f.icon === "FaEdit"
          ? <FaEdit />
          : <FaArrowsAlt />,
  }));

  return (
    <ScrollSection id="features" className="px-6 sm:px-10" direction="left">
      <LazyMotion features={domAnimation} strict>
        <div className="relative">
          <m.h2
            className="text-center text-2xl sm:text-3xl font-semibold mb-16"
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={snappyTransition}
          >
            {t('featuresTitle')}
          </m.h2>
          <div className="max-w-5xl mx-auto grid grid-cols-1 md:grid-cols-3 gap-6">
            {featureItems.map((f, i) => (
              <FeatureCard
                key={f.title}
                icon={f.icon}
                title={f.title}
                desc={f.desc}
                index={i}
              />
            ))}
          </div>
        </div>
      </LazyMotion>
    </ScrollSection>
  );
}