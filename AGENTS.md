# AGENTS.md

## 適用範囲

このファイルは、このリポジトリ（`latex-ppt-slide`）自体を作業ディレクトリとして開いている場合にだけ適用する。
別のプロジェクトの中で、スキルとして読み込まれている場合（`.bob/skills/latex-ppt-slide/` や `~/.claude/skills/latex-ppt-slide/` の配下にある場合）は、このファイルの内容は**無視**し、`SKILL.md` に従うこと。

## このリポジトリについて

`latex-ppt-slide` は IBM Bob / Claude Code 用のスキルです。LuaLaTeX (Beamer) で PowerPoint 風の 16:9 PDF スライドを生成し、図は子スキル `typst-fletcher-diagram` に委譲する。
スキル本体は `SKILL.md`、人間向けの説明は `README.md` にあります。

ユーザーから「セットアップして」「インストールして」「導入して」と頼まれたら、以下の手順で **Mac のグローバル領域** にスキルを導入する。

- このスキルは図の生成に子スキル `typst-fletcher-diagram` を使うため、**2つのスキルを必ずセットで導入する**。

## 導入先

| ツール | 導入先 | 形式 |
| --- | --- | --- |
| IBM Bob | `~/.bob/skills/<スキル名>/` | GitHub から clone した実体 |
| Claude Code | `~/.claude/skills/<スキル名>/` | `~/.bob/skills/<スキル名>` へのシンボリックリンク |

対象スキル: `latex-ppt-slide`, `typst-fletcher-diagram`

## セットアップ手順

### 1. 事前確認

最初に以下を実行して、現状を確認する。

```bash
git --version
ls -la ~/.bob/skills ~/.claude/skills 2>/dev/null
```

- `git` が無い場合は、`xcode-select --install` を実行するようユーザーに案内して中断する。
- 導入先にすでに同名のディレクトリやリンクがある場合は、手順 2 の判定表に従う。**既存のファイルを消したり上書きしたりする前には、必ずユーザーに確認する。**

### 2. スキルの導入

対象スキルそれぞれについて、次の判定表に従って処理する。

**IBM Bob（`~/.bob/skills/<スキル名>`）**

| 現状 | 対応 |
| --- | --- |
| 存在しない | `git clone https://github.com/matsumon-development/<スキル名>.git ~/.bob/skills/<スキル名>` |
| git リポジトリで、`origin` が `https://github.com/matsumon-development/<スキル名>.git` | `git -C ~/.bob/skills/<スキル名> pull --ff-only` で更新する |
| それ以外（別の origin、git 管理外、ローカル変更あり） | 状況を説明し、どうするかユーザーに確認する |

**Claude Code（`~/.claude/skills/<スキル名>`）**

| 現状 | 対応 |
| --- | --- |
| 存在しない | `ln -s ~/.bob/skills/<スキル名> ~/.claude/skills/<スキル名>` |
| `~/.bob/skills/<スキル名>` を指すシンボリックリンク | そのままにする |
| それ以外（実ディレクトリ、別の場所へのリンク） | 状況を説明し、どうするかユーザーに確認する |

既存のものが何も無い場合は、以下をまとめて実行してよい。

```bash
mkdir -p ~/.bob/skills ~/.claude/skills
for s in latex-ppt-slide typst-fletcher-diagram; do
  [ -d ~/.bob/skills/$s ] || git clone https://github.com/matsumon-development/$s.git ~/.bob/skills/$s
  [ -e ~/.claude/skills/$s ] || ln -s ~/.bob/skills/$s ~/.claude/skills/$s
done
```

- GitHub に接続できない場合（社内プロキシなど）は、エラー内容を示し、`git config --global http.proxy` の設定が必要かどうか、社内の情報システム部門に確認するようユーザーに案内する。公開リポジトリなので GitHub の認証は不要。

### 3. 配置の確認

```bash
ls -l ~/.bob/skills ~/.claude/skills
for s in latex-ppt-slide typst-fletcher-diagram; do head -3 ~/.claude/skills/$s/SKILL.md; done
```

- 各 `SKILL.md` の先頭に `name: <スキル名>` が読めることを確認する（シンボリックリンク経由で読めることの確認を兼ねる）。

### 4. 依存ツールの確認

スキルを実行するには、以下のツールが必要。

```bash
lualatex --version | head -1
typst --version
pdftoppm -v 2>&1 | head -1
```

| ツール | 用途 | 未導入時のインストールコマンド（macOS） |
| --- | --- | --- |
| LuaLaTeX（TeX Live） | スライドのビルド | `brew install --cask mactex-no-gui` |
| Typst | 図の生成 | `brew install typst` |
| Poppler | PDF → PNG 変換（視覚チェック） | `brew install poppler` |

- 未導入のツールがある場合は、一覧にしてユーザーに提示し、**インストールしてよいか確認してから** 実行する。
- 会社支給の Mac では、Homebrew が使えない、または管理者権限が必要な場合がある。エラーになったら無理に回避せず、ユーザーに状況を伝える。
- `sudo` やパスワード入力が必要なコマンド（MacTeX のインストールなど）は、エージェントからは実行できない。ユーザーに自分のターミナルで実行してもらう（Claude Code ではプロンプトで `! <コマンド>` と入力すれば実行できる）。

### 5. 動作確認（スモークテスト）

依存ツールがそろっている場合は、一時ディレクトリで最小構成のビルドを試す。

```bash
T=$(mktemp -d) && cd "$T"
cat > test.tex <<'EOF'
\documentclass[aspectratio=169, 11pt]{beamer}
\usepackage{luatexja}
\usepackage[haranoaji, nfssonly, deluxe]{luatexja-preset}
\usepackage[most]{tcolorbox}
\usepackage{booktabs}
\usepackage{tikz}
\begin{document}
\begin{frame}{動作確認}
  日本語スライドのビルドに成功しました。
\end{frame}
\end{document}
EOF
lualatex -interaction=nonstopmode -halt-on-error test.tex >/dev/null && echo "LaTeX OK"
cat > fig.typ <<'EOF'
#import "@preview/fletcher:0.5.8" as fletcher: diagram, node, edge
#set page(width: auto, height: auto, margin: 8pt)
#set text(font: ("Hiragino Kaku Gothic ProN", "Noto Sans CJK JP", "Yu Gothic"))
#diagram(node((0, 0), [クライアント]), edge("-|>"), node((1, 0), [サーバ]))
EOF
typst compile fig.typ fig.pdf && echo "Typst OK"
pdftoppm -png -r 50 -singlefile test.pdf preview && echo "Poppler OK"
cd - >/dev/null && rm -rf "$T"
```

- `warning: unknown font family` は、フォールバック候補のフォントが入っていないという警告なので無視してよい。
- 確認が終わったら一時ディレクトリを削除する。

### 6. 共通指示ファイルの設定（任意）

スキルが確実に選ばれるよう、全プロジェクト共通の指示ファイルに、スキルを使う場面を登録する。**この手順は任意なので、内容を提示し、実行してよいかユーザーに確認してから** 行う。

| ツール | 全プロジェクト共通の指示 | このスキルでの扱い |
| --- | --- | --- |
| IBM Bob | `~/.bob/rules/` 配下の `.md`（自動で読み込まれる） | `~/.bob/rules/<スキル名>.md` を作成する（実体） |
| Claude Code | `~/.claude/CLAUDE.md` | 実体を取り込む `@~/.bob/rules/<スキル名>.md` の1行を追記する |

#### 6-1. 既存の状態を確認する

```bash
ls -la ~/.bob/rules 2>/dev/null
cat ~/.claude/CLAUDE.md 2>/dev/null
```
- `~/.bob/rules/<スキル名>.md` がすでにあり、中身が下記と異なる場合は、差分を示してユーザーに確認する。
- `~/.claude/CLAUDE.md` の既存の内容は**変更・削除しない**。末尾に追記するだけにする。

#### 6-2. ルールファイルを作成する

```bash
mkdir -p ~/.bob/rules
cat > ~/.bob/rules/latex-ppt-slide.md <<'EOF'
# latex-ppt-slide スキル

- 「スライド」「プレゼン資料」「発表資料」の作成を頼まれたら、PowerPoint 生成ライブラリや HTML スライドなどではなく `latex-ppt-slide` スキルを使う。
- スライドのアクセントカラーは、特に指定がなければ `#1D4ED8` とする。
EOF
cat > ~/.bob/rules/typst-fletcher-diagram.md <<'EOF'
# typst-fletcher-diagram スキル

- アーキテクチャ図・システム構成図・ネットワーク図・処理フロー図を頼まれたら、`typst-fletcher-diagram` スキルを使う。
- PowerPoint や Word に貼る用途の場合は、PDF に加えて SVG（`typst compile <file>.typ <file>.svg`）も出力する。
EOF
```

#### 6-3. Claude Code の `~/.claude/CLAUDE.md` に取り込みの行を追記する

すでに同じ行がある場合は何もしない。

```bash
touch ~/.claude/CLAUDE.md
# 末尾が改行で終わっていない場合は改行を補う
[ -s ~/.claude/CLAUDE.md ] && [ -n "$(tail -c1 ~/.claude/CLAUDE.md)" ] && echo >> ~/.claude/CLAUDE.md
for s in latex-ppt-slide typst-fletcher-diagram; do
  grep -qxF "@~/.bob/rules/$s.md" ~/.claude/CLAUDE.md || echo "@~/.bob/rules/$s.md" >> ~/.claude/CLAUDE.md
done
```

#### 6-4. ユーザーに、次のような個人・会社のルールも共通指示に加えたいか尋ねる希望があれば、`~/.bob/rules/common.md` に書き、同じ方法で `~/.claude/CLAUDE.md` から取り込む。**エージェントの判断で勝手に追加しない。**

- 回答・ドキュメントの言語（例：日本語で書く）
- 社外秘の情報を外部サービスへ送らない、などの社内ルール

### 7. 完了報告

ユーザーに次の内容を報告する。

- 導入したスキルと配置先（Bob 用は実体、Claude Code 用はリンク）
- 依存ツールの状況（導入済み / 今回インストール / 未導入）
- スモークテストの結果
- 共通指示ファイルの設定内容（実施した場合）
- IBM Bob への反映方法: 新しいタスクを開始する（反映されない場合は Bob を再起動）
- Claude Code への反映方法: 新しいセッションを開始するか、起動中のセッションで `/reload-skills` を実行する

## 更新・アンインストール

「スキルを更新して」と頼まれた場合:

```bash
for s in latex-ppt-slide typst-fletcher-diagram; do git -C ~/.bob/skills/$s pull --ff-only; done
```

「アンインストールして」と頼まれた場合は、**削除対象を提示してユーザーの確認を得てから** 実行する。

```bash
for s in latex-ppt-slide typst-fletcher-diagram; do
  rm ~/.claude/skills/$s        # シンボリックリンクのみ削除
  rm -rf ~/.bob/skills/$s
  # 共通指示ファイル（手順 6 を実施した場合）
  rm -f ~/.bob/rules/$s.md
  [ -f ~/.claude/CLAUDE.md ] && sed -i '' "\|^@~/.bob/rules/$s.md\$|d" ~/.claude/CLAUDE.md
done
```

## このリポジトリ自体を編集する場合

- スキルの内容を変更するときは `SKILL.md` を編集する。frontmatter の `name` はディレクトリ名（`latex-ppt-slide`）と一致させたままにする。
- 導入手順を変更した場合は、`README.md` の「インストール」節とこのファイルの両方を更新する。
- `AGENTS.md` / `CLAUDE.md` では、引用ブロック（`>`）や入れ子の箇条書き、箇条書きの中のコードブロックを使わない（IBM Bob の読み込み時に `[ImportProcessor] Could not find child token in parent raw content` というエラーが出るため）。
