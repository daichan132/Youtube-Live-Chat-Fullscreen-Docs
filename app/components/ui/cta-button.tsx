import { FaChrome, FaFirefox, FaGithub } from "react-icons/fa";
import { useTranslation } from "react-i18next";
import { ShimmerButton } from "./shimmer-button";

export function CTAButton({
  href,
  icon,
  label,
  primary = false,
  outline = false,
  shimmerBackground,
}: {
  href: string;
  icon: React.ReactNode;
  label: string;
  primary?: boolean;
  outline?: boolean;
  shimmerBackground?: string;
}) {
  if (outline) {
    return (
      <a
        href={href}
        target="_blank"
        rel="noopener noreferrer"
        className="inline-flex items-center justify-center gap-2.5 h-12 px-6 rounded-full font-medium transition-all duration-150 focus:outline-none focus:ring-2 focus:ring-primary focus:ring-offset-2 w-full sm:w-auto active:scale-95 bg-white/40 dark:bg-white/10 backdrop-blur-2xl border border-white/50 dark:border-white/20 text-foreground shadow-lg shadow-black/5 hover:bg-white/60 dark:hover:bg-white/20 hover:shadow-xl"
      >
        {icon}
        <span>{label}</span>
      </a>
    );
  }

  return (
    <ShimmerButton
      href={href}
      target="_blank"
      rel="noopener noreferrer"
      className="w-full sm:w-auto"
      background={shimmerBackground || "var(--primary)"}
    >
      {icon}
      <span>{label}</span>
    </ShimmerButton>
  );
}

export function HeroButtons() {
  const { t } = useTranslation();

  return (
    <div className="flex flex-col sm:flex-row gap-3 w-full sm:w-auto">
      <CTAButton
        href="https://chromewebstore.google.com/detail/youtube-live-chat-fullscr/dlnjcbkmomenmieechnmgglgcljhoepd"
        icon={<FaChrome className="text-lg" />}
        label={t('chrome')}
        primary
        shimmerBackground="oklch(0.55 0.25 12)"
      />
      <CTAButton
        href="https://addons.mozilla.org/ja/firefox/addon/youtube-live-chat-fullscreen/"
        icon={<FaFirefox className="text-lg" />}
        label={t('firefox')}
        primary
        shimmerBackground="oklch(0.55 0.2 250)"
      />
      <CTAButton
        href="https://github.com/daichan132/Youtube-Live-Chat-Fullscreen"
        icon={<FaGithub className="text-lg" />}
        label={t('github')}
        outline
      />
    </div>
  );
}
