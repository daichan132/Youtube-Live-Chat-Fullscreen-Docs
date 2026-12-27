# CLAUDE.md

YouTube Live Chat Fullscreen ブラウザ拡張機能の[公式サイト](https://daichan132.github.io/Youtube-Live-Chat-Fullscreen-Docs/)。Astro が 55 言語の静的ページを生成する。Node.js 24 とリポジトリ同梱の Yarn 4 を使う。依存関係は yarn.lock で管理し、npm は使わない。

## 開発と確認

```sh
yarn install --immutable
yarn dev              # http://localhost:4321/ja/
yarn typecheck        # astro check と tsc
yarn build            # dist/ を生成
yarn playwright install chromium firefox webkit
yarn test             # ビルド済みの本番パスを 3 エンジンで確認
yarn preview --host 127.0.0.1 --port 4331
```

開発時は `/`、本番では `/Youtube-Live-Chat-Fullscreen-Docs/` がベースパス。リンクと静的ファイルのパスは `src/i18n/index.ts` の `base` を使う。main への push で `.github/workflows/deploy.yml` が GitHub Pages に公開する。

## サイトの構成

- `src/pages/[...lang].astro` が各言語の本文と言語の自動選択を担当する。英語はルートに置き、日本語などは言語別パスを使う。共通のメタデータと構造化データは `src/layouts/Site.astro`、サイトマップは `src/pages/sitemap.xml.ts` で生成する。英語の地域別3ページの正規URLは英語のルートに統一する。
- `src/pages/[...lang]/guide.astro` が英語、日本語、繁体字の動画ガイドを生成する。本文は `src/i18n/guides/`、字幕は `public/guide-*.vtt` にある。`src/lib/guides.ts` は字幕から動画の目次と書き起こしを生成する。ビルド後に `yarn test tests/seo.spec.ts` で各言語のリンク、動画、サイトマップの整合性を確認できる。
- `src/i18n/languages.json` と `src/i18n/locales/*.json` がサイトの言語一覧と文言。見出しは 2 要素で構成し、インストールラベルでは `{browser}` を置換する。
- `src/components/` にナビゲーション、配布先、デモ、ガイドを配置。サイトの配色は `src/styles/global.css` と `html[data-theme=dark]` で切り替える。
- `src/scripts/demo.ts` が動画、全画面表示、架空のチャットを担当する。入力内容はページ内に留める。
- `src/scripts/overlay.tsx` と `settings.tsx` は拡張機能の UI を遅延読み込みし、Shadow DOM に配置する。状態はデモ専用のメモリ上のストアに保持する。
- `src/scripts/chatFrame.tsx` がローカルのメッセージを同一オリジンの空の iframe に移し、本体のスタイル、入力フォーカス、チャットのみ表示の遷移とスクロール制御を適用する。
- `scripts/extension.mjs` は公開済みの固定コミットから `.extension/` を生成する。Git に記録された隣の拡張機能リポジトリか、GitHub を利用する。`@/` はこの生成ディレクトリを参照する。更新時はリビジョンと関連する依存関係を確認する。
- Blender のシーンや動画の再生成、使用素材については [art/README.md](art/README.md) を参照。プレビューの起動中に `yarn share` を実行すると共有画像を、`yarn guide` を実行すると使い方の操作画像を更新できる。
