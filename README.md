# latex-ppt-slide

IBM Bob 用のスキルです。LuaLaTeX (Beamer) を使って、学術論文調ではない **PowerPoint 風のビジネス・技術プレゼンテーション（16:9 PDF）** を生成・ビルドし、PNG 化して視覚的にレイアウトを検証します。

- 章ラベル ＋ タイトル ＋ 結論リード文の3層ヘッダ
- フラットカード（`pptcard`）・KPI ボックス（`\kpibox`）などのコンポーネント
- 情報密度・余白・3色ルールによるオーバーフロー防止
- アーキテクチャ図は子スキル [typst-fletcher-diagram](https://github.com/matsumon-development/typst-fletcher-diagram) に委譲してベクター PDF で埋め込み

## インストール

プロジェクトの `.bob/skills/` 配下に配置します。図の生成に子スキル `typst-fletcher-diagram` を使うため、**両方を導入してください**。

```bash
# git submodule で導入する場合
git submodule add https://github.com/matsumon-development/latex-ppt-slide.git .bob/skills/latex-ppt-slide
git submodule add https://github.com/matsumon-development/typst-fletcher-diagram.git .bob/skills/typst-fletcher-diagram

# 単純にコピーする場合
git clone https://github.com/matsumon-development/latex-ppt-slide.git .bob/skills/latex-ppt-slide
git clone https://github.com/matsumon-development/typst-fletcher-diagram.git .bob/skills/typst-fletcher-diagram
```

## 必要なツール

| ツール | 用途 |
| --- | --- |
| TeX Live（LuaLaTeX + `luatexja` + 原ノ味フォント + `beamer` / `tcolorbox` / `booktabs` / `tikz`） | スライドのビルド |
| [Typst](https://github.com/typst/typst) | 子スキルでの図の生成 |
| Poppler（`pdftoppm`） | PDF → PNG 変換（視覚チェック） |

```bash
# macOS
brew install --cask mactex-no-gui
brew install typst poppler

# Ubuntu / Debian
sudo apt install -y texlive-luatex texlive-lang-japanese texlive-latex-extra \
  texlive-pictures texlive-fonts-recommended poppler-utils fonts-noto-cjk
# Typst: https://github.com/typst/typst/releases
```

詳しい導入手順・トラブルシューティングは [general-presentation の README](https://github.com/matsumon-development/general-presentation#環境構築) を参照してください。

## 使い方

Bob に次のように依頼すると、このスキルが使われます。

- 「このメモをもとにスライドを作って」
- 「プレゼン資料を LaTeX で作成して」
- 「Beamer でパワポ風の資料にして」

成果物は作業ディレクトリの `slides.tex` / `slides.pdf` / `figures/` です。

## License

[MIT](LICENSE)
