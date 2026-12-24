---
name: latex-ppt-slide
description: LuaLaTeX (Beamer) を用いて、PowerPoint風のモダンなビジネス・技術プレゼンテーションスライド（16:9 PDF）を生成・ビルド・視覚検証する。アーキテクチャ図やシステム構成図・フロー図が必要な場合は、子スキル typst-fletcher-diagram を呼び出してベクターPDFを生成しスライドへ埋め込む。「スライドを作って」「プレゼン資料をLaTeXで作成して」「Beamerでパワポ風の資料にして」と依頼されたときに使用する。
allowed-tools: Read Write Edit Skill Bash(python3 */latex-ppt-slide/scripts/*) Bash(python */latex-ppt-slide/scripts/*) Bash(py -3 */latex-ppt-slide/scripts/*) Bash(python3 */typst-fletcher-diagram/scripts/*) Bash(python */typst-fletcher-diagram/scripts/*) Bash(py -3 */typst-fletcher-diagram/scripts/*) Bash(lualatex *) Bash(rm *)
---

# LaTeX (Beamer) パワポ風スライド生成スキル（親スキル）

ユーザーのテーマ・設計書・メモをもとに、学術論文調ではない**モダンなビジネス・技術プレゼンテーション（PowerPoint）風の 16:9 PDF スライド**を LuaLaTeX で作成する。
システム構成図やアーキテクチャ図を含む場合は、自身で長大な TikZ を書かず、子スキル **`typst-fletcher-diagram`** を呼び出して図パーツを生成・統合する。

---

## 0. スキルのファイル構成

以下、この `SKILL.md` があるディレクトリを `<skill_dir>` と書く（Claude Code ではスキル読み込み時に示されるベースディレクトリ。分からない場合は `.bob/skills/latex-ppt-slide`、`~/.bob/skills/latex-ppt-slide`、`~/.claude/skills/latex-ppt-slide` の順に探す）。

**実行・コピー専用のファイル（中身を読まない）**

次のファイルは `Read` や `cat` などで開かず、コマンドの実行だけで使う。使い方・出力・終了コードはこの `SKILL.md` に書いてあり、中身を読んでもコンテキストを消費するだけである。例外は、ユーザーからスキル自体の修正や調査を頼まれた場合だけとする。

| パス | 役割 | 使い方 |
| --- | --- | --- |
| `<skill_dir>/scripts/init.py` | テンプレートのコピー（既存の `slides.tex` は上書きしない） | `init.py slides.tex` |
| `<skill_dir>/scripts/build.py` | ビルド → はみ出し警告の抽出 → PNG 化 | `build.py [--dpi N] [--no-preview] slides.tex`、後片付けは `build.py --clean slides.tex` |
| `<skill_dir>/scripts/doctor.py` | 依存ツールの確認と雛形の試しビルド（引数なし） | ビルドが環境の問題で失敗したときに実行する |
| `<skill_dir>/assets/pptslide.sty` | プリアンブル一式（色・ヘッダ・フッター・コンポーネント） | `init.py` がコピーする。**編集もしない**。マクロの仕様は `references/components.md` で確かめる |
| `<skill_dir>/assets/slides-template.tex` | 表紙と各レイアウトパターンのサンプルフレーム | `init.py` が `slides.tex` としてコピーする。読むのはコピー後の `slides.tex` だけにする（既存の `slides.tex` に無いパターンを追加するときだけ、このファイルを読んでよい） |

**必要なときに読むファイル**

| パス | 内容 | 読む場面 |
| --- | --- | --- |
| `<skill_dir>/references/components.md` | マクロの引数・色・寸法・パターン別のポイント | マクロの使い方や寸法を確かめたいとき |

スクリプトは Python 3.9 以降（標準ライブラリのみ）で動く。**Python の仮想環境は用意しない**。仮想環境の作成や `pip install` は不要なので行わず、PATH にある Python でそのまま実行する。以下のコマンド例の `python3` は、Windows では `python`（見つからない場合は `py -3`）に読み替える。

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
   - 数値成果・比較データは `\kpibox` や `booktabs` を使ったクリーンな表にする。
   - **システムアーキテクチャ図・コンポーネント図・ネットワーク構成図・複雑な処理フローが必要な場合**：
     - 必ず **`typst-fletcher-diagram` スキルを使って**、`figures/<diagram_name>.pdf` を生成する（Claude Code では `Skill` ツールで呼び出す。IBM Bob などスキルを呼び出すツールが無い環境では、`<skill_dir>/../typst-fletcher-diagram/SKILL.md` を読み込んでその手順に従う）。
     - 2〜3個の箱を並べるだけの極めて単純な概念図や表紙装飾のみ、スライド内のインライン `TikZ` を使用する。
5. **カラーパレットの統制（3色ルール）**
   - **ベース（背景）**: 白（`#FFFFFF`）およびカード内薄灰（`#F8FAFC`）
   - **メイン（文字・見出し）**: ダークスレート（`#1E293B`）
   - **アクセント（強調・ボーダー）**: 1色のみ（デフォルトはビジネスブルー `#1D4ED8`。テーマや指定色があれば `\usepackage[accent=XXXXXX]{pptslide}` で変更し、図にも同じ色を使う）

---

## 2. 子スキル `typst-fletcher-diagram` との連携仕様

`typst-fletcher-diagram` を呼び出す際は、Beamer の 16:9 スライド上で図中の文字が極小化・粗大化しないよう、**配置レイアウトに応じた配置枠と出力先**を明確に伝えて依頼する。

- **出力先パス**: `figures/<diagram_name>.pdf`（およびソース `figures/<diagram_name>.typ`）
- **配置枠（Beamer `160mm × 90mm` 基準。`\pptfigure[0.55]` で埋め込んだときの最大サイズ）**:
  - **全面図解スライド**: `135mm × 47mm`
  - **左右2カラム（左図・右解説）スライド**: `85mm × 47mm`
- 子スキルには、配置枠を `--target 135x47` のように `build.py` に渡して、**枠に収めたときの本文の実効サイズが 7pt 以上になるか**を確認するよう伝える。
- **フォント・配色の一貫性**: 図中の文字サイズは `8pt〜8.5pt` 基準、枠線・文字色は `#1E293B` / `#334155`。アクセント色を変えた場合は、図の `c-accent` も同じ色にするよう伝える。
- **LaTeX 側での埋め込み方法**:
  ```latex
  \pptfigure[0.55]{figures/<diagram_name>.pdf}
  ```

---

## 3. テンプレート（`assets/`）

新規作成時は、テンプレートを作業ディレクトリにコピーして始める。プリアンブルを自分で書き起こさない。

```bash
python3 <skill_dir>/scripts/init.py slides.tex
```

- `pptslide.sty` は常に最新版になる（古ければ置き換える）。`slides.tex` が既にある場合は上書きしないので、既存のスライドを修正するときにも実行してよい。

- `slides.tex` の冒頭は `\documentclass[aspectratio=169, 11pt]{beamer}` と `\usepackage{pptslide}` だけでよい。`pptslide.sty` が日本語フォント・パッケージ・色・ヘッダ・フッター・コンポーネントをすべて設定する。
- **`pptslide.sty` は編集しない**。スライド固有の調整は `slides.tex` 側で行う。
- 使えるコンポーネント（詳細は `references/components.md`）:

| マクロ | 用途 |
| --- | --- |
| `\sectioneyebrow{章名}` | タイトル上の章ラベル（フレームの外で設定） |
| `\lead{文}` | タイトル直下の結論リード文 |
| `\begin{pptcard}{見出し}` | 左アクセント線付きのフラットカード |
| `\kpibox{ラベル}{数値}{補足}` | KPI 数値の強調ボックス |
| `\numbadge{01}` | 番号バッジ（`pptcard` の見出し用） |
| `\pptfigure[0.55]{figures/x.pdf}` | 図の埋め込み（未生成ならプレースホルダ） |
| `\pptcover{タイトル}{サブタイトル}{日付 ／ 発表者}` | 表紙（`[plain]` フレーム内） |

---

## 4. スライドパターン設計ガイド

内容に応じて以下のレイアウトパターンを使い分け、単調なページ連続を避ける。各パターンのコードは `init.py` がコピーした `slides.tex` に入っているので、該当するフレームを複製して書き換え、使わないフレームは削除する。

| パターン | 使う場面 | 構成 |
| --- | --- | --- |
| 表紙 | 冒頭 | `[plain]` フレームに `\pptcover` |
| 比較・対比 | 現状と新方式、A案とB案 | 2カラム（`0.48\textwidth`）× `pptcard` |
| 3要素の並列 | 手順・施策・特長が3つ | 3カラム（`0.31\textwidth`）× `pptcard` ＋ `\numbadge` |
| 全面図解型 | コンポーネントや矢印ラベルが多い図 | `\lead` ＋ `\pptfigure[0.55]`（配置枠 `135mm × 47mm`） |
| 左図・右解説型 | 比較的コンパクトな図 | 左 `0.62\textwidth` に図、右 `0.35\textwidth` に「設計のポイント」の `pptcard`（配置枠 `85mm × 47mm`） |
| 定量成果・サマリー | 数値成果 | 上段に `\kpibox` × 3、下段に要因の `pptcard` |
| 表 | 複数項目の比較 | `tabularx` ＋ `booktabs`（縦罫線なし） |

---

## 5. 実行ワークフロー（図の委譲・ビルド・視覚セルフチェック）

スライドを生成・編集した後は、**必ず以下の全ステップを実行してから完了報告を行うこと**。

1. **全体構成と図解リストの確定**
   - スライド全枚の「章アイブロウ」「タイトル」「リード文」「レイアウトパターン」を設計する。
   - アーキテクチャ図・構成図が必要なスライドを洗い出し、図ごとにファイル名（`figures/<diagram_name>.pdf`）と配置パターン（全面図解型か左図・右解説型か）を決める。
2. **子スキル `typst-fletcher-diagram` の呼び出し（図の先行生成）**
   - 図が必要なスライドがある場合、`.tex` を書く前に **`typst-fletcher-diagram` スキルを使って図を生成する**（呼び出し方は「1. デザイン・レイアウト原則」の 4 を参照）。
   - 図に登場する全コンポーネント・インタフェース・矢印ラベル・グループ枠・凡例・配置枠（例：`135mm × 47mm`）・出力先（`figures/<diagram_name>.pdf`）・アクセント色を漏れなく渡す。
   - 子スキルの完了後、`figures/<diagram_name>.pdf` が生成されていることを確認する。
3. **テンプレートのコピーと `slides.tex` の作成**
   - 「3. テンプレート」の `init.py` で `pptslide.sty` と `slides.tex` を用意し、手順 1 の設計に沿ってフレームを書き換える。
4. **ビルド**
   ```bash
   python3 <skill_dir>/scripts/build.py slides.tex
   ```
   - 総ページ数を確定させるための複数回のコンパイル、警告の抽出、`preview_page-*.png` の生成までを行う。
   - 終了コード `0`: 警告なし。手順 5 に進む。
   - 終了コード `1`（ビルド失敗）: 表示されたエラー箇所を修正して再実行する。`lualatex` が見つからない、パッケージが無いなど環境の問題に見える場合は `python3 <skill_dir>/scripts/doctor.py` を実行して原因を確かめ、ユーザーに伝える。
   - スクリプトが `Operation not permitted` で読めない、lualatex がフォントキャッシュに書き込めないなどの場合は、Antigravity CLI などのサンドボックスで外部のパスへのアクセスが遮断されている。回避策を探し続けず、`~/.bob/skills` と `~/Library/texlive`（Windows では `~/.texlive<年>`） を許可して起動し直すよう（Antigravity CLI では `agy --add-dir <パス>`）ユーザーに伝える。
   - 終了コード `64`: 引数の誤り、または `.tex` が見つからない。コマンドとパスを直す。
   - 終了コード `2`（警告あり）: 一覧のページ番号（推定）を手がかりに修正する。
     - `Overfull \vbox`（縦のはみ出し）・`Overfull \hbox`（横のはみ出し）: 文章量を削る、2枚に分割する、`\pptfigure` の高さを下げる。
     - `Figure ... not found`: 図が未生成。手順 2 に戻る。
     - `Missing character`: フォントに無い文字（絵文字など）。別の表現に置き換える。
5. **視覚レイアウト検査（必須）**
   - `build.py` が表示した `preview_page-*.png` を `Read` ツールで**全枚**開き、以下をチェックする：
     - テキストや埋め込み図がフッターやカード枠からはみ出していないか（警告が出ないはみ出しもある）
     - 埋め込んだ図の中の文字が小さすぎて潰れていないか（潰れている場合は左図・右解説型から全面図解型へ変更するか、子スキルを再度呼んで図の配置・縦横比を調整する）
     - スライド下部に不自然な巨大空白や極端な詰め込みがないか
   - 問題があれば `slides.tex`（または子スキル経由で `.typ`）を修正し、手順 4 から繰り返して解消を確認する。
6. **クリーンアップと完了報告**
   ```bash
   python3 <skill_dir>/scripts/build.py --clean slides.tex
   ```
   - LaTeX の補助ファイルと `preview_page-*.png` を削除し、成果物である `slides.tex`・`slides.pdf`・`pptslide.sty`・`figures/` を残して完了報告する。
