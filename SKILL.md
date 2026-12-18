---
name: latex-ppt-slide
description: LuaLaTeX (Beamer) を用いて、PowerPoint風のモダンなビジネス・技術プレゼンテーションスライド（16:9 PDF）を生成・ビルド・視覚検証する。アーキテクチャ図やシステム構成図・フロー図が必要な場合は、子スキル typst-fletcher-diagram を呼び出してベクターPDFを生成しスライドへ埋め込む。「スライドを作って」「プレゼン資料をLaTeXで作成して」「Beamerでパワポ風の資料にして」と依頼されたときに使用する。
allowed-tools: Read Write Edit Skill Bash(lualatex *) Bash(pdftoppm *) Bash(mkdir *) Bash(rm *)
---

# LaTeX (Beamer) パワポ風スライド生成スキル（親スキル）

ユーザーのテーマ・設計書・メモをもとに、学術論文調ではない**モダンなビジネス・技術プレゼンテーション（PowerPoint）風の 16:9 PDF スライド**を LuaLaTeX で作成する。
システム構成図やアーキテクチャ図を含む場合は、自身で長大な TikZ を書かず、子スキル **`typst-fletcher-diagram`** を呼び出して図パーツを生成・統合する。

---

## 1. デザイン・レイアウト原則（学術 Beamer 臭の排除）

1. **16:9 ワイドスクリーン & ゴシック体統一**
   - `aspectratio=169`（キャンバス寸法 `160mm × 90mm`）を必ず指定し、和文・欧文ともにサンセリフ体（ゴシック体）で統一する。
   - Beamer 標準のナビゲーションアイコン、グラデーション背景、ドロップシャドウ、過剰なヘッダタブはすべて無効化する。
2. **章ラベル ＋ タイトル ＋ 結論リード文の3層ヘッダ**
   - 必要に応じてタイトル直上に章・セクション名を示す `\sectioneyebrow{...}` を置く。
   - スライドタイトルは体言止め（例：「1-1. システムの基盤アーキテクチャ」）、タイトル直下の `\lead{...}` にはそのスライドの結論・要点を1〜2行で言い切る（例：「本システムは、アプリサーバとデータベースサーバの2コンポーネントで構成する。」）。
3. **情報密度の制限（オーバーフロー防止）**
   - 本文フォントは `11pt` 基準（注釈・表内でも `9pt` 未満にしない）。
   - 1スライドあたりのテキスト量は**最大5〜7行**、箇条書きは**1ブロック3〜5項目以内**に抑える。
   - 画面全体の**30%以上を余白**として残す。1枚に収まらない場合は文字を縮小せず、2枚のスライドに分割する。
4. **視覚的構造化と子スキルへの図解委譲（重要）**
   - 並列要素は `columns` 環境とフラットカード（`pptcard`）で2〜3カラムに並べる。
   - 数値成果・比較データは `kpibox` や `booktabs` を使ったクリーンな表にする。
   - **システムアーキテクチャ図・コンポーネント図・ネットワーク構成図・複雑な処理フローが必要な場合**：
     - 必ず **`typst-fletcher-diagram` スキルを使って**、`figures/<diagram_name>.pdf` を生成する（Claude Code では `Skill` ツールで呼び出す。IBM Bob などスキルを呼び出すツールが無い環境では、同じスキルディレクトリ内の `../typst-fletcher-diagram/SKILL.md` を読み込んでその手順に従う）。
     - 2〜3個の箱を並べるだけの極めて単純な概念図や表紙装飾のみ、スライド内のインライン `TikZ` を使用する。
5. **カラーパレットの統制（3色ルール）**
   - **ベース（背景）**: 白（`#FFFFFF`）およびカード内薄灰（`#F8FAFC`）
   - **メイン（文字・見出し）**: ダークスレート（`#1E293B`）
   - **アクセント（強調・ボーダー）**: 1色のみ（デフォルトはビジネスブルー `#1D4ED8`、テーマや指定色があれば統一して変更可）

---

## 2. 子スキル `typst-fletcher-diagram` との連携仕様

`typst-fletcher-diagram` を呼び出す際は、Beamer の 16:9 スライド上で図中の文字が極小化・粗大化しないよう、**配置レイアウトに応じた目標サイズと出力先**を明確に伝えて依頼する。

- **出力先パス**: `figures/<diagram_name>.pdf`（およびソース `figures/<diagram_name>.typ`）
- **目標サイズ指定の目安（Beamer `160mm × 90mm` 基準）**:
  - **全面図解スライド**に配置する場合：目標幅 `135mm`・目標高さ `54mm` 以内に収まるバランスで作図させる。
  - **左右2カラム（左図・右解説）スライド**に配置する場合：目標幅 `88mm`・目標高さ `54mm` 以内に収まるバランスで作図させる。
- **フォント・配色の一貫性**: 図中の文字サイズは `8pt〜8.5pt` 基準、枠線・文字色は `#1E293B` / `#334155`、強調色はスライドの `Accent` カラーと合わせるよう指示する。
- **LaTeX 側での埋め込み方法**:
  ```latex
  \includegraphics[width=\linewidth, height=0.60\textheight, keepaspectratio]{figures/<diagram_name>.pdf}
  ```

---

## 3. ベーステンプレート（プリアンブル標準構成）

新規作成時は以下のプリアンブルとカスタムコンポーネントをベースとして `slides.tex` を構築する。

```latex
\documentclass[aspectratio=169, 11pt]{beamer}

% 日本語・フォント設定（LuaLaTeX）
\usepackage{luatexja}
\usepackage[haranoaji, nfssonly, deluxe]{luatexja-preset}
\renewcommand{\familydefault}{\sfdefault}
\renewcommand{\kanjifamilydefault}{\gtdefault}

% パッケージ
\usepackage{graphicx}
\usepackage{booktabs}
\usepackage{tabularx}
\usepackage{colortbl}
\usepackage[most]{tcolorbox}
\usepackage{tikz}
\usetikzlibrary{arrows.meta, positioning, shapes.geometric, fit, calc}

% カラー定義
\definecolor{BgLight}{HTML}{F8FAFC}
\definecolor{TextMain}{HTML}{1E293B}
\definecolor{TextMuted}{HTML}{64748B}
\definecolor{Accent}{HTML}{1D4ED8}
\definecolor{AccentSoft}{HTML}{EFF6FF}
\definecolor{BorderGray}{HTML}{CBD5E1}

% Beamer テーマ初期化（装飾排除）
\usetheme{default}
\usecolortheme{default}
\setbeamertemplate{navigation symbols}{}
\setbeamercolor{normal text}{fg=TextMain, bg=white}
\setbeamercolor{structure}{fg=Accent}
\setbeamertemplate{itemize items}{\textcolor{Accent}{\textbullet}}
\setlength{\leftmargini}{1.2em}

% 章・セクション表示用アイブロウ（任意で各フレーム前に更新）
% \ifx\currenteyebrow\empty で空判定するため、\long でない * 付きで定義する
\newcommand*{\currenteyebrow}{}
\newcommand*{\sectioneyebrow}[1]{\renewcommand*{\currenteyebrow}{#1}}

% スライドタイトル（アイブロウ + タイトル + アクセント下線）
\setbeamertemplate{frametitle}{%
  \vspace{0.55em}%
  \begin{beamercolorbox}[wd=\paperwidth, leftskip=1.8em, rightskip=1.8em]{frametitle}%
    \ifx\currenteyebrow\empty\else
      {\fontsize{8.5}{11}\selectfont\bfseries\color{Accent}\currenteyebrow}\par\vspace{0.15em}%
    \fi
    {\fontsize{17}{21}\selectfont\bfseries\color{TextMain}\insertframetitle\par}%
    \vspace{0.35em}%
    {\color{Accent}\hrule height 1.2pt}%
  \end{beamercolorbox}%
  \vspace{0.2em}%
}

% フッター（左: タイトル/コピーライト、右: ページ番号）
\setbeamertemplate{footline}{%
  \begin{beamercolorbox}[wd=\paperwidth, leftskip=1.8em, rightskip=1.8em, dp=0.75em]{footline}%
    \fontsize{8}{10}\selectfont\color{TextMuted}%
    \insertshorttitle \hfill \insertframenumber\ / \inserttotalframenumber%
  \end{beamercolorbox}%
}

% コンポーネント1: タイトル直下の結論リード文
\newcommand{\lead}[1]{%
  \vspace{-0.15em}%
  {\fontsize{11.5}{16}\selectfont\color{TextMain}#1}\par%
  \vspace{0.55em}%
}

% コンポーネント2: フラットカードボックス（左アクセント線付き）
\newtcolorbox{pptcard}[2][]{%
  enhanced,
  colback=BgLight,
  colframe=BorderGray,
  coltitle=TextMain,
  fonttitle=\bfseries\fontsize{11}{14}\selectfont,
  attach title to upper={\par\vspace{0.3em}},
  title={#2},
  boxrule=0.5pt,
  leftrule=3pt,
  colbacktitle=BgLight,
  borderline west={3pt}{0pt}{Accent},
  arc=2pt,
  left=8pt, right=8pt, top=6pt, bottom=6pt,
  #1
}

% コンポーネント3: KPI数値強調ボックス
% \kpibox[幅]{ラベル}{数値}{補足}（幅の既定値は \linewidth。横並びは columns 環境の各カラムに1つずつ置く）
\newcommand{\kpibox}[4][\linewidth]{%
  \begin{tcolorbox}[
    enhanced, width=#1, colback=AccentSoft, colframe=Accent,
    boxrule=0.6pt, arc=3pt, left=8pt, right=8pt, top=8pt, bottom=8pt,
    halign=center
  ]
    {\fontsize{9}{11}\selectfont\bfseries\color{TextMuted}#2}\par\vspace{0.2em}
    {\fontsize{22}{26}\selectfont\bfseries\color{Accent}#3}\par\vspace{0.2em}
    {\fontsize{8.5}{11}\selectfont\color{TextMain}#4}
  \end{tcolorbox}%
}
```

---

## 4. スライドパターン設計ガイド

内容に応じて以下のレイアウトパターンを使い分け、単調なページ連続を避ける。

- **表紙スライド（`[plain]`）**: 左寄せの大きなタイトル（`26pt` 太字）＋サブタイトル＋日付・発表者名。左端にアクセントカラーの縦帯（`TikZ`）を1本入れて引き締める。表紙直後の本編開始時に `\sectioneyebrow{...}` を設定する。
- **比較・対比スライド**: `columns` 環境で左右2カラム（`0.48\textwidth` ずつ）に分割し、それぞれ `pptcard` で囲む。
- **3要素の並列スライド**: `columns` 環境で3カラム（`0.31\textwidth` ずつ）にし、番号バッジ（`01`, `02`, `03`）を見出しに付ける。
- **定量成果・サマリースライド**: 上段に3つの `\kpibox` を横並び配置し、下段に背景・要因の解説カードを置く。`\kpibox` は既定で行幅いっぱいに広がるため、横並びにするときは `columns` 環境の各カラム（`0.31\textwidth` ずつ）に1つずつ置く。
  ```latex
  \begin{columns}[T, onlytextwidth]
    \column{0.31\textwidth}\kpibox{処理時間}{-42\%}{夜間バッチの平均}
    \column{0.31\textwidth}\kpibox{障害件数}{3→0}{直近四半期}
    \column{0.31\textwidth}\kpibox{運用工数}{-25h}{月あたり}
  \end{columns}
  ```
- **アーキテクチャ・図解スライド（`typst-fletcher-diagram` 連携）**:
  - **全面図解型**: コンポーネント数や矢印ラベルが多い図に使用。スライド中央に `figures/<diagram_name>.pdf` を配置する（`height=0.62\textheight` 目安）。
  - **左図・右解説型**: 比較的コンパクトな図に使用。左側（`0.62\textwidth`）に `figures/<diagram_name>.pdf`、右側（`0.35\textwidth`）に「設計のポイント」をまとめた `pptcard` を配置する。

---

## 5. 実行ワークフロー（図の委譲・ビルド・視覚セルフチェック）

スライドを生成・編集した後は、**必ず以下の全ステップを実行してから完了報告を行うこと**。

1. **全体構成と図解リストの確定**
   - スライド全枚の「章アイブロウ」「タイトル」「リード文」「レイアウト種別」を設計する。
   - アーキテクチャ図・構成図が必要なスライドを洗い出し、図ごとにファイル名（`figures/<diagram_name>.pdf`）と配置枠サイズ（全面型か左右分割型か）を決める。
2. **子スキル `typst-fletcher-diagram` の呼び出し（図の先行生成）**
   - 図が必要なスライドがある場合、`.tex` を書く前に **`typst-fletcher-diagram` スキルを使って図を生成する**（呼び出し方は「1. デザイン・レイアウト原則」の 4 を参照）。
   - 図の作成にあたっては、図に登場する全コンポーネント・インタフェース・矢印ラベル・グループ枠・凡例・目標サイズ（例：`135mm × 54mm`）・出力先（`figures/<diagram_name>.pdf`）を漏れなく渡す。
   - 子スキルの完了後、`figures/<diagram_name>.pdf` が生成されていることを確認する。
3. **LuaLaTeX コンパイル（2回実行）**
   - 相互参照や総ページ数（`\inserttotalframenumber`）を確定させるため2回実行する。
   ```bash
   lualatex -interaction=nonstopmode -halt-on-error slides.tex
   lualatex -interaction=nonstopmode -halt-on-error slides.tex
   ```
   - `.log` を確認し、`Overfull \vbox`（縦はみ出し）や `Overfull \hbox`（横はみ出し）の警告が出ている場合は、該当スライドの文章量を削るか図の高さ倍率を調整する。
4. **画像化と視覚レイアウト検査（必須）**
   - コンパイル成功後、PDF を PNG 画像に変換して `Read` ツールで全ページを視覚確認する。
   ```bash
   pdftoppm -png -r 150 slides.pdf preview_page
   ```
   - `Read` ツールで `preview_page-*.png` を全枚開き、以下をチェックする：
     - テキストや埋め込み図（`figures/*.pdf`）がフッターやカード枠からはみ出していないか
     - 埋め込んだ図の中の文字が小さすぎて潰れていないか（潰れている場合は左右分割型から全面図解型へ変更するか、子スキルを再度呼んで図の横幅・配置を調整する）
     - スライド下部に不自然な巨大空白や極端な詰め込みがないか
   - レイアウト崩れを発見した場合は `.tex`（または子スキル経由で `.typ`）を修正し、再コンパイル・再画像化を行って問題が解消されたことを確認する。
5. **クリーンアップと完了報告**
   - 一時生成した `preview_page-*.png` と LaTeX 補助ファイル（`.aux`, `.log`, `.nav`, `.out`, `.snm`, `.toc`, `.vrb`）を削除し、成果物である `slides.tex`・`slides.pdf`・`figures/` を残して完了報告する。
