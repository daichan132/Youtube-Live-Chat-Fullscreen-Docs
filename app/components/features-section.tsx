import { LazyMotion, domAnimation, m } from "framer-motion";
import { FaComments, FaEdit, FaArrowsAlt } from "react-icons/fa";
import { useTranslation } from "react-i18next";
import { MagicCard } from "~/components/ui/magic-card";
import { GradientText } from "~/components/ui/gradient-text";

const cardEntrance = {
  hidden: { opacity: 0, y: 40, rotateX: 8 },
  visible: (i: number) => ({
    opacity: 1,
    y: 0,
    rotateX: 0,
    transition: {
      delay: i * 0.12,
      type: "spring" as const,
      stiffness: 300,
      damping: 25,
    },
  }),
};

const snappyTransition = {
  type: "spring" as const,
  stiffness: 400,
  damping: 30,
};

const cardAccents = [
  { gradient: "oklch(0.55 0.25 12)", label: "01" },
  { gradient: "oklch(0.55 0.2 250)", label: "02" },
  { gradient: "oklch(0.6 0.15 180)", label: "03" },
];

interface FeatureCardProps {
  icon: React.ReactNode;
  title: string;
  desc: string;
  index: number;
}

export function FeatureCard({ icon, title, desc, index }: FeatureCardProps) {
  const accent = cardAccents[index] || cardAccents[0];

  return (
    <m.div
      className="h-full"
      custom={index}
      variants={cardEntrance}
      initial="hidden"
      whileInView="visible"
      viewport={{ once: true, amount: 0.3 }}
      style={{ perspective: 800 }}
    >
      <MagicCard
        className="h-full p-8 rounded-3xl bg-white/40 dark:bg-white/5 backdrop-blur-2xl border-white/50 dark:border-white/10 overflow-hidden"
        gradientColor={accent.gradient}
        gradientSize={250}
        gradientOpacity={0.2}
      >
        {/* Top shine highlight */}
        <div
          className="absolute top-0 left-0 right-0 h-[1px]"
          style={{
            background: `linear-gradient(90deg, transparent, ${accent.gradient}40, transparent)`,
          }}
        />
        <div className="relative z-10">
          {/* Decorative card number */}
          <span
            className="absolute -top-1 -right-1 text-5xl font-display opacity-30 dark:opacity-40 select-none"
            style={{ color: accent.gradient }}
          >
            {accent.label}
          </span>

          <div
            className="w-14 h-14 mb-5 rounded-2xl flex items-center justify-center text-xl text-white shadow-lg"
            style={{
              background: `linear-gradient(135deg, ${accent.gradient}, ${accent.gradient})`,
              boxShadow: `0 8px 24px -4px ${accent.gradient}40, 0 0 0 1px ${accent.gradient}20`,
            }}
          >
            {icon}
          </div>
          <h3 className="font-semibold text-base text-card-foreground mb-2">
            {title}
          </h3>
          <p className="text-sm text-muted-foreground leading-relaxed">
            {desc}
          </p>
        </div>
      </MagicCard>
    </m.div>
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
    <LazyMotion features={domAnimation} strict>
      <section id="features" className="relative h-screen flex flex-col justify-center px-10 sm:px-16 snap-start snap-always">
        <div className="relative">
          <m.h2
            className="text-center text-2xl sm:text-3xl font-semibold mb-16"
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={snappyTransition}
          >
            <GradientText from="var(--primary)" to="var(--accent)">
              {t('featuresTitle')}
            </GradientText>
          </m.h2>
          <div className="max-w-6xl mx-auto grid grid-cols-1 md:grid-cols-3 gap-6">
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
      </section>
    </LazyMotion>
  );
}
