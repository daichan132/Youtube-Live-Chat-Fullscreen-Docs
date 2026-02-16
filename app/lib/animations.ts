import { type Variants } from "framer-motion";

// 共通アニメーション設定
export const fadeUp: Variants = {
  hidden: { opacity: 0, y: 20 },
  visible: (i: number = 0) => ({
    opacity: 1,
    y: 0,
    transition: {
      delay: 0.1 + i * 0.05,
      duration: 0.4,
      ease: [0.25, 0.1, 0.25, 1],
    },
  }),
};

// Scale付きfadeUp（ヒーローセクション用）
export const fadeUpScale: Variants = {
  hidden: { opacity: 0, y: 30, scale: 0.95 },
  visible: (i: number = 0) => ({
    opacity: 1,
    y: 0,
    scale: 1,
    transition: {
      delay: i * 0.15,
      type: "spring",
      stiffness: 300,
      damping: 25,
    },
  }),
};

// カード入場アニメーション（3D回転付き）
export const cardEntrance: Variants = {
  hidden: { opacity: 0, y: 40, rotateX: 8 },
  visible: (i: number = 0) => ({
    opacity: 1,
    y: 0,
    rotateX: 0,
    transition: {
      delay: i * 0.12,
      type: "spring",
      stiffness: 300,
      damping: 25,
    },
  }),
};
