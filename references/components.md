# pptslide.sty コンポーネント・リファレンス

`assets/pptslide.sty` が提供するマクロ・環境と、レイアウトパターンごとの使い方の詳細。
マクロの仕様はここにまとめてあるので、`pptslide.sty` の中身は読まなくてよい。各パターンの動くコードは、`init.py` が新規作成した `slides.tex` に入っている。

## プリアンブル

```latex
\documentclass[aspectratio=169, 11pt]{beamer}
\usepackage{pptslide}                 % アクセント色は既定の #1D4ED8
\usepackage[accent=0F766E]{pptslide}  % アクセント色を変える場合（# なしの16進6桁）
\title{発表タイトル}                  % フッター左に表示される
```

- `luatexja`・原ノ味フォント・`graphicx`・`booktabs`・`tabularx`・`colortbl`・`tcolorbox`・`tikz` は `pptslide.sty` が読み込む。`slides.tex` 側で読み込み直さない。
- 追加のパッケージが必要なら、`\usepackage{pptslide}` の後に書く。
- フレームの内容は上揃え（`t`）が既定。上下中央に置きたいフレームだけ `\begin{frame}[c]` とする。

## 色

| 色名 | 値 | 用途 |
| --- | --- | --- |
| `Accent` | `#1D4ED8`（オプションで変更） | 強調・ボーダー・アイブロウ・下線 |
| `AccentSoft` | `#EFF6FF`（変更時は `Accent!7!white`） | KPI ボックスの背景 |
| `TextMain` | `#1E293B` | 本文・見出し |
| `TextMuted` | `#64748B` | 補足・フッター |
| `BgLight` | `#F8FAFC` | カードの背景 |
| `BorderGray` | `#CBD5E1` | カードの枠線 |

本文中の強調は `\textcolor{Accent}{\textbf{...}}` を使い、これ以外の色を増やさない（3色ルール）。

## マクロ・環境

| マクロ | 書式 | 説明 |
| --- | --- | --- |
| `\sectioneyebrow` | `\sectioneyebrow{1. 現状と課題}` | 以降のフレームのタイトル上に章ラベルを表示する。フレームの外に書く。`\sectioneyebrow{}` で消える |
| `\lead` | `\lead{結論の文}` | タイトル直下の結論リード文。1〜2行で言い切る |
| `pptcard` | `\begin{pptcard}[tcolorbox オプション]{見出し} ... \end{pptcard}` | 左アクセント線付きのフラットカード。高さをそろえるなら `[equal height group=g1]` |
| `\kpibox` | `\kpibox[幅]{ラベル}{数値}{補足}` | KPI 数値の強調ボックス。幅の既定は `\linewidth` |
| `\numbadge` | `\numbadge{01}` | アクセント色の番号バッジ。`pptcard` の見出しに `{\numbadge{01}\ 見出し}` と書く |
| `\pptfigure` | `\pptfigure[0.55]{figures/name.pdf}` | 図を中央揃えで埋め込む。引数は `\textheight` に対する高さの上限（既定 `0.55`）。ファイルが無い場合は破線のプレースホルダを描き、`build.py` が警告する |
| `\pptcover` | `\pptcover{タイトル}{サブタイトル}{日付 ／ 発表者}` | 表紙。`\begin{frame}[plain]` の中で使う。左端にアクセント色の縦帯が入る |

## レイアウトの寸法（16:9、`160mm × 90mm`）

- 本文領域: 幅 約 `140mm`（`\linewidth`）、高さ 約 `85mm`（`\textheight`）。
- アイブロウ・タイトル・2行のリード文の下に残る高さは 約 `50mm`。`\pptfigure` の高さを `0.55`（約 `47mm`）より大きくすると、2行のリード文と組み合わせたときにはみ出しやすい。リード文が1行なら `0.60` まで上げられる。
- 図の配置枠（子スキルに伝える目標サイズ）:

| パターン | `\pptfigure` | 配置枠（幅 × 高さ） |
| --- | --- | --- |
| 全面図解型 | `[0.55]`（本文幅いっぱい） | `135mm × 47mm` |
| 左図・右解説型 | `[0.55]`（`0.62\textwidth` のカラム内） | `85mm × 47mm` |

## パターン別のポイント

- **表紙**: `\pptcover` を使う。表紙の直後、本編の最初のフレームの前に `\sectioneyebrow{...}` を置く。
- **比較・対比**: `columns` 環境（`[T, onlytextwidth]`）で `0.48\textwidth` × 2。それぞれ `pptcard` で囲む。
- **3要素の並列**: `0.31\textwidth` × 3。見出しに `\numbadge{01}`〜`\numbadge{03}`。本文は各2行程度に抑える。
- **定量成果**: `\kpibox` を `0.31\textwidth` × 3 のカラムに1つずつ置き、`\vspace{0.8em}` を挟んで解説の `pptcard` を置く。
- **全面図解型**: `\lead` の直後に `\pptfigure[0.55]{...}`。コンポーネント数や矢印ラベルが多い図に使う。
- **左図・右解説型**: 左 `0.62\textwidth` に `\pptfigure`、右 `0.35\textwidth` に「設計のポイント」の `pptcard`。比較的コンパクトな図に使う。
- **表**: `tabularx` と `booktabs`（`\toprule` / `\midrule` / `\bottomrule`）。縦罫線は使わない。行間は `\renewcommand{\arraystretch}{1.25}`。
