# AGENTS.md

> **適用範囲**: このファイルは、このリポジトリ（`latex-ppt-slide`）自体を作業ディレクトリとして開いている場合にだけ適用する。
> 別のプロジェクトの中で、スキルとして読み込まれている場合（`.bob/skills/latex-ppt-slide/` や `~/.claude/skills/latex-ppt-slide/` の配下にある場合）は、このファイルの内容は**無視**し、`SKILL.md` に従うこと。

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

### 6. 完了報告

ユーザーに次の内容を報告する。

- 導入したスキルと配置先（Bob 用は実体、Claude Code 用はリンク）
- 依存ツールの状況（導入済み / 今回インストール / 未導入）
- スモークテストの結果
- 反映方法:
  - **IBM Bob**: 新しいタスクを開始する（反映されない場合は Bob を再起動）
  - **Claude Code**: 新しいセッションを開始するか、起動中のセッションで `/reload-skills` を実行する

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
done
```

## このリポジトリ自体を編集する場合

- スキルの内容を変更するときは `SKILL.md` を編集する。frontmatter の `name` はディレクトリ名（`latex-ppt-slide`）と一致させたままにする。
- 導入手順を変更した場合は、`README.md` の「インストール」節とこのファイルの両方を更新する。
