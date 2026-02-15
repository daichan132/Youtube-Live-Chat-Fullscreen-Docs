# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

YouTube Live Chat Fullscreen ブラウザ拡張機能の公式ドキュメント＆ランディングページ。React Router v7 ベースの SPA として構築され、GitHub Pages にデプロイされる。

公開URL: https://daichan132.github.io/Youtube-Live-Chat-Fullscreen-Docs/

## Development Commands

```bash
yarn dev          # 開発サーバー起動 (http://localhost:5173)
yarn build        # プロダクションビルド (build/client に出力)
yarn typecheck    # TypeScript型チェック (react-router typegen + tsc)
yarn deploy       # GitHub Pages へデプロイ
```

**パッケージマネージャー:** Yarn 4 (Berry) — `yarn.lock` を使用。npm は使わない。
**Node.js:** v22 以上推奨 (mise.toml で v24 指定)

## Architecture

### Tech Stack
- **React 19** + **React Router 7** (SSR無効、SPAモード)
- **Vite 7** (ビルド & 開発サーバー)
- **Tailwind CSS 4** + **shadcn/ui** (new-york スタイル)
- **Framer Motion** (アニメーション、`domAnimation` で遅延ロード)
- **i18next** (56言語対応の国際化)

### Source Structure (`app/`)
- `root.tsx` — ルートレイアウト、エラーバウンダリ、HydrateFallback
- `routes.ts` — ルート定義 (インデックスのみ)
- `routes/home.tsx` — メインページ (HeroSection → FeatureSection → SupportSection のスクロールスナップ構成)
- `components/` — ページセクションコンポーネント (hero, features, support)
- `components/ui/` — 再利用可能なUIコンポーネント群 (shadcn/ui パターン)
- `lib/i18n.ts` — i18next 設定 (言語検出、HTTP バックエンド)
- `lib/animations.ts` — 共有 Framer Motion バリアント
- `lib/utils.ts` — `cn()` ユーティリティ (clsx + tailwind-merge)

### Key Patterns

**パスエイリアス:** `~/*` → `./app/*` (tsconfig.json で定義)

**本番/開発のベースURL分岐:** `vite.config.ts` と `react-router.config.ts` の両方で `NODE_ENV` に基づきベースパスを切り替え。本番は `/Youtube-Live-Chat-Fullscreen-Docs/`、開発は `/`。

**i18n翻訳ファイル:** `public/locales/{{lng}}.json` に各言語の翻訳を配置。翻訳テキストに `<b>`, `<br>`, `<i>` タグを含む場合は `TextWithTags` コンポーネントで安全にパースする。

**UIコンポーネント:** shadcn/ui のパターンに従い `cva` (Class Variance Authority) でバリアントを定義。新しいUIコンポーネントは `app/components/ui/` に配置。

**テーマ:** CSS カスタムプロパティで light/dark モードをサポート。OKLCH カラースペース使用。`.dark` クラスで切り替え。
