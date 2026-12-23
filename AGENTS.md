# AGENTS.md

## 適用範囲

このファイルは、このリポジトリ（`latex-ppt-slide`）自体を作業ディレクトリとして開いている場合にだけ適用する。
別のプロジェクトの中で、スキルとして読み込まれている場合（`.bob/skills/latex-ppt-slide/`、`~/.claude/skills/latex-ppt-slide/`、`~/.gemini/config/skills/latex-ppt-slide/` の配下にある場合）は、このファイルの内容は**無視**し、`SKILL.md` に従うこと。

## このリポジトリについて

`latex-ppt-slide` は IBM Bob / Claude Code / Antigravity CLI 用のスキルです。LuaLaTeX (Beamer) で PowerPoint 風の 16:9 PDF スライドを生成し、図は子スキル `typst-fletcher-diagram` に委譲する。
スキル本体は `SKILL.md`、人間向けの説明は `README.md` にあります。

ユーザーから「セットアップして」「インストールして」「導入して」と頼まれたら、以下の手順で **ユーザーのホームディレクトリ配下（全プロジェクト共通の領域）** にスキルを導入する。macOS と Windows に対応している。

- このスキルは図の生成に子スキル `typst-fletcher-diagram` を使うため、**2つのスキルを必ずセットで導入する**。

## 導入先

| ツール | 導入先 | 形式 |
| --- | --- | --- |
| IBM Bob | `~/.bob/skills/<スキル名>/` | GitHub から clone した実体 |
| Claude Code | `~/.claude/skills/<スキル名>/` | macOS: `~/.bob/skills/<スキル名>` へのシンボリックリンク。Windows: 同じ場所へのジャンクション |
| Antigravity CLI（`agy`） | `~/.gemini/config/skills/<スキル名>/` | Claude Code と同じ形式のリンク |

対象スキル: `latex-ppt-slide`, `typst-fletcher-diagram`

Windows では `~` は `%USERPROFILE%`（PowerShell では `$HOME`、例: `C:\Users\<ユーザー名>`）を指す。

## OS ごとのコマンドの使い分け

各手順には、macOS 用（bash / zsh）と Windows 用（PowerShell）のコマンドを載せている。最初に OS を確認し、該当する方だけを使う。

- Windows では、PowerShell のコマンドを使う。Claude Code の Bash ツール（Git Bash）から実行する場合は、PowerShell のコマンドを `powershell.exe -NoProfile -Command '...'` に渡す。
- Windows の Git Bash では `ln -s` がリンクではなくコピーを作るため、使わない。Claude Code 用のリンクは、管理者権限が不要なジャンクション（`New-Item -ItemType Junction`）で作る。
- スクリプトは Python で書かれている。macOS では `python3`、Windows では `python`（見つからない場合は `py -3`）で実行する。

## Antigravity CLI での注意

- Antigravity CLI もリポジトリ直下のこの `AGENTS.md` を読み込む。ルールファイルは 24,000 バイトを超えると切り詰められる。
- Antigravity CLI のサンドボックスは、ワークスペースの外を読み書きできない。スキルのスクリプト（`~/.bob/skills`）と LuaLaTeX のフォントキャッシュ（macOS: `~/Library/texlive`、Windows: `~/.texlive<年>`）を使えるよう、`--add-dir` を付けて起動する必要がある。設定ファイルで恒久的に許可する方法は確認できていないため、シェルのエイリアス（PowerShell では `$PROFILE` の関数）にするよう案内する。
- 初回の図のビルドでは Fletcher のダウンロードにネットワークが必要だが、サンドボックスはネットワークを遮断する。1回だけサンドボックス外での実行を許可するか、事前に手順 4 の `doctor.py` を実行してダウンロードしておく。

macOS:

```bash
agy --add-dir ~/.bob/skills --add-dir ~/Library/texlive
```

Windows（PowerShell。Windows でのリンクの認識とキャッシュの場所は未検証）:

```powershell
agy --add-dir "$HOME\.bob\skills" --add-dir "$HOME\.texlive2026"
```

## セットアップ手順

### 1. 事前確認

最初に以下を実行して、現状を確認する。

macOS:

```bash
git --version
python3 --version
ls -la ~/.bob/skills ~/.claude/skills ~/.gemini/config/skills 2>/dev/null
```

Windows（PowerShell）:

```powershell
git --version
python --version
Get-ChildItem "$HOME\.bob\skills", "$HOME\.claude\skills", "$HOME\.gemini\config\skills" -ErrorAction SilentlyContinue | Select-Object FullName, LinkType, Target
```

- `git` が無い場合は、macOS では `xcode-select --install`、Windows では `winget install --id Git.Git` を実行するようユーザーに案内して中断する。
- Python 3.9 以降が無い場合は、手順 4 の表のコマンドで導入するようユーザーに案内する（スキルの導入自体は先に進めてよい）。
- 導入先にすでに同名のディレクトリやリンクがある場合は、手順 2 の判定表に従う。**既存のファイルを消したり上書きしたりする前には、必ずユーザーに確認する。**

### 2. スキルの導入

対象スキルそれぞれについて、次の判定表に従って処理する。

**IBM Bob（`~/.bob/skills/<スキル名>`）**

| 現状 | 対応 |
| --- | --- |
| 存在しない | `git clone https://github.com/matsumon-development/<スキル名>.git ~/.bob/skills/<スキル名>` |
| git リポジトリで、`origin` が `https://github.com/matsumon-development/<スキル名>.git` | `git -C ~/.bob/skills/<スキル名> pull --ff-only` で更新する |
| それ以外（別の origin、git 管理外、ローカル変更あり） | 状況を説明し、どうするかユーザーに確認する |

**Claude Code（`~/.claude/skills/<スキル名>`）と Antigravity CLI（`~/.gemini/config/skills/<スキル名>`）**

| 現状 | 対応 |
| --- | --- |
| 存在しない | macOS: `ln -s` でリンクを作る、Windows: ジャンクションを作る（下のコマンド） |
| `~/.bob/skills/<スキル名>` を指すシンボリックリンク / ジャンクション | そのままにする |
| それ以外（実ディレクトリ、別の場所へのリンク） | 状況を説明し、どうするかユーザーに確認する |

既存のものが何も無い場合は、以下をまとめて実行してよい。

macOS:

```bash
mkdir -p ~/.bob/skills ~/.claude/skills ~/.gemini/config/skills
for s in latex-ppt-slide typst-fletcher-diagram; do
  [ -d ~/.bob/skills/$s ] || git clone https://github.com/matsumon-development/$s.git ~/.bob/skills/$s
  for d in ~/.claude/skills ~/.gemini/config/skills; do
    [ -e $d/$s ] || ln -s ~/.bob/skills/$s $d/$s
  done
done
```

Windows（PowerShell）:

```powershell
$links = "$HOME\.claude\skills", "$HOME\.gemini\config\skills"
New-Item -ItemType Directory -Force "$HOME\.bob\skills", $links[0], $links[1] | Out-Null
foreach ($s in "latex-ppt-slide", "typst-fletcher-diagram") {
  if (-not (Test-Path "$HOME\.bob\skills\$s")) { git clone "https://github.com/matsumon-development/$s.git" "$HOME\.bob\skills\$s" }
  foreach ($d in $links) {
    if (-not (Test-Path "$d\$s")) { New-Item -ItemType Junction -Path "$d\$s" -Target "$HOME\.bob\skills\$s" | Out-Null }
  }
}
```

- GitHub に接続できない場合（社内プロキシなど）は、エラー内容を示し、`git config --global http.proxy` の設定が必要かどうか、社内の情報システム部門に確認するようユーザーに案内する。公開リポジトリなので GitHub の認証は不要。

### 3. 配置の確認

macOS:

```bash
ls -l ~/.bob/skills ~/.claude/skills ~/.gemini/config/skills
for s in latex-ppt-slide typst-fletcher-diagram; do head -3 ~/.claude/skills/$s/SKILL.md ~/.gemini/config/skills/$s/SKILL.md; done
```

Windows（PowerShell）:

```powershell
Get-ChildItem "$HOME\.claude\skills", "$HOME\.gemini\config\skills" | Select-Object FullName, LinkType, Target
foreach ($s in "latex-ppt-slide", "typst-fletcher-diagram") { Get-Content "$HOME\.claude\skills\$s\SKILL.md", "$HOME\.gemini\config\skills\$s\SKILL.md" -Encoding UTF8 -TotalCount 3 }
```

- 各 `SKILL.md` の先頭に `name: <スキル名>` が読めることを確認する（リンク経由で読めることの確認を兼ねる）。

### 4. 依存ツールの確認と動作確認

スキルに同梱の `doctor.py` で、依存ツールの確認と、テンプレートの試しビルド（スモークテスト）をまとめて行う。確認するだけで、インストールや設定の変更は行わない。子スキル `typst-fletcher-diagram` の `doctor.py` も続けて実行される。

macOS:

```bash
python3 ~/.bob/skills/latex-ppt-slide/scripts/doctor.py
```

Windows（PowerShell）:

```powershell
python "$HOME\.bob\skills\latex-ppt-slide\scripts\doctor.py"
```

| ツール | 用途 | macOS | Windows |
| --- | --- | --- | --- |
| Python 3.9 以降 | スクリプトの実行 | `xcode-select --install`（標準で入っていることが多い） | `winget install --id Python.Python.3.12` |
| LuaLaTeX（TeX Live） | スライドのビルド | `brew install --cask mactex-no-gui` | https://tug.org/texlive/windows.html の `install-tl-windows.exe` |
| Typst | 図の生成 | `brew install typst` | `winget install --id Typst.Typst` |
| PDF → PNG 変換 | 視覚チェック | `brew install poppler` | TeX Live 付属の `rungs` を使うので通常は不要 |

- 終了コードが `0` ならすべて OK。`1` の場合は、`NG` の行と `!!` の行に不足しているものと、その OS での対処方法が表示される。
- `lualatex` が PATH に無くても、`/Library/TeX/texbin`（macOS）や `C:\texlive\<年>\bin\windows`（Windows）にあれば、スクリプトが自動で補う。
- PDF → PNG 変換は、Poppler（`pdftoppm`）→ Ghostscript → TeX Live 付属の `rungs` の順に、見つかったものを使う。
- 初回は Typst が Fletcher パッケージをダウンロードするため、インターネット接続が必要。
- 未導入のツールがある場合は、一覧にしてユーザーに提示し、**インストールしてよいか確認してから** 実行する。インストール後は `doctor.py` をもう一度実行する（Windows では、PATH を反映させるために新しいターミナルを開き直す必要がある場合がある）。
- 会社支給の PC では、Homebrew や winget が使えない、または管理者権限が必要な場合がある。エラーになったら無理に回避せず、ユーザーに状況を伝える。
- `sudo` やパスワード入力、Windows のユーザーアカウント制御（UAC）の確認が必要なコマンド（MacTeX や TeX Live のインストールなど）は、エージェントからは実行できない。ユーザーに自分のターミナルで実行してもらう（Claude Code ではプロンプトで `! <コマンド>` と入力すれば実行できる）。

### 5. 共通指示ファイルの設定（任意）

スキルが確実に選ばれるよう、全プロジェクト共通の指示ファイルに、スキルを使う場面を登録する。**この手順は任意なので、内容を提示し、実行してよいかユーザーに確認してから** 行う。

| ツール | 全プロジェクト共通の指示 | このスキルでの扱い |
| --- | --- | --- |
| IBM Bob | `~/.bob/rules/` 配下の `.md`（自動で読み込まれる） | `~/.bob/rules/<スキル名>.md` を作成する（実体） |
| Claude Code | `~/.claude/CLAUDE.md` | 実体を取り込む `@~/.bob/rules/<スキル名>.md` の1行を追記する |

#### 5-1. 既存の状態を確認する

macOS:

```bash
ls -la ~/.bob/rules 2>/dev/null
cat ~/.claude/CLAUDE.md 2>/dev/null
```

Windows（PowerShell）:

```powershell
Get-ChildItem "$HOME\.bob\rules" -ErrorAction SilentlyContinue
Get-Content "$HOME\.claude\CLAUDE.md" -Encoding UTF8 -ErrorAction SilentlyContinue
```

- `~/.bob/rules/<スキル名>.md` がすでにあり、中身が下記と異なる場合は、差分を示してユーザーに確認する。
- `~/.claude/CLAUDE.md` の既存の内容は**変更・削除しない**。末尾に追記するだけにする。

#### 5-2. ルールファイルを作成する

macOS:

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

Windows（PowerShell）。BOM 付きの UTF-8 にならないよう、`Set-Content` ではなく .NET の API で書き込む。

```powershell
New-Item -ItemType Directory -Force "$HOME\.bob\rules" | Out-Null
$enc = New-Object System.Text.UTF8Encoding $false
[IO.File]::WriteAllText("$HOME\.bob\rules\latex-ppt-slide.md", @'
# latex-ppt-slide スキル

- 「スライド」「プレゼン資料」「発表資料」の作成を頼まれたら、PowerPoint 生成ライブラリや HTML スライドなどではなく `latex-ppt-slide` スキルを使う。
- スライドのアクセントカラーは、特に指定がなければ `#1D4ED8` とする。
'@, $enc)
[IO.File]::WriteAllText("$HOME\.bob\rules\typst-fletcher-diagram.md", @'
# typst-fletcher-diagram スキル

- アーキテクチャ図・システム構成図・ネットワーク図・処理フロー図を頼まれたら、`typst-fletcher-diagram` スキルを使う。
- PowerPoint や Word に貼る用途の場合は、PDF に加えて SVG（`typst compile <file>.typ <file>.svg`）も出力する。
'@, $enc)
```

#### 5-3. Claude Code の `~/.claude/CLAUDE.md` に取り込みの行を追記する

すでに同じ行がある場合は何もしない。

macOS:

```bash
touch ~/.claude/CLAUDE.md
# 末尾が改行で終わっていない場合は改行を補う
[ -s ~/.claude/CLAUDE.md ] && [ -n "$(tail -c1 ~/.claude/CLAUDE.md)" ] && echo >> ~/.claude/CLAUDE.md
for s in latex-ppt-slide typst-fletcher-diagram; do
  grep -qxF "@~/.bob/rules/$s.md" ~/.claude/CLAUDE.md || echo "@~/.bob/rules/$s.md" >> ~/.claude/CLAUDE.md
done
```

Windows（PowerShell）:

```powershell
$md = "$HOME\.claude\CLAUDE.md"
$enc = New-Object System.Text.UTF8Encoding $false
if (-not (Test-Path $md)) { [IO.File]::WriteAllText($md, "", $enc) }
$text = [IO.File]::ReadAllText($md)
# 末尾が改行で終わっていない場合は改行を補う
if ($text.Length -gt 0 -and -not $text.EndsWith("`n")) { [IO.File]::AppendAllText($md, "`n", $enc) }
foreach ($s in "latex-ppt-slide", "typst-fletcher-diagram") {
  $line = "@~/.bob/rules/$s.md"
  if (-not ([IO.File]::ReadAllLines($md) -contains $line)) { [IO.File]::AppendAllText($md, "$line`n", $enc) }
}
```

#### 5-4. ユーザーに、次のような個人・会社のルールも共通指示に加えたいか尋ねる希望があれば、`~/.bob/rules/common.md` に書き、同じ方法で `~/.claude/CLAUDE.md` から取り込む。**エージェントの判断で勝手に追加しない。**

- 回答・ドキュメントの言語（例：日本語で書く）
- 社外秘の情報を外部サービスへ送らない、などの社内ルール

### 6. 完了報告

ユーザーに次の内容を報告する。

- 導入したスキルと配置先（Bob 用は実体、Claude Code 用はリンク。Windows ではジャンクション）
- 依存ツールの状況（導入済み / 今回インストール / 未導入）
- スモークテストの結果
- 共通指示ファイルの設定内容（実施した場合）
- IBM Bob への反映方法: 新しいタスクを開始する（反映されない場合は Bob を再起動）
- Claude Code への反映方法: 新しいセッションを開始するか、起動中のセッションで `/reload-skills` を実行する
- Antigravity CLI への反映方法: 新しいセッションを開始する。「Antigravity CLI での注意」の `--add-dir` を付けて起動するよう案内する

## 更新・アンインストール

「スキルを更新して」と頼まれた場合:

macOS:

```bash
for s in latex-ppt-slide typst-fletcher-diagram; do git -C ~/.bob/skills/$s pull --ff-only; done
```

Windows（PowerShell）:

```powershell
foreach ($s in "latex-ppt-slide", "typst-fletcher-diagram") { git -C "$HOME\.bob\skills\$s" pull --ff-only }
```

「アンインストールして」と頼まれた場合は、**削除対象を提示してユーザーの確認を得てから** 実行する。

macOS:

```bash
for s in latex-ppt-slide typst-fletcher-diagram; do
  rm ~/.claude/skills/$s ~/.gemini/config/skills/$s   # シンボリックリンクのみ削除
  rm -rf ~/.bob/skills/$s
  # 共通指示ファイル（手順 5 を実施した場合）
  rm -f ~/.bob/rules/$s.md
  [ -f ~/.claude/CLAUDE.md ] && sed -i '' "\|^@~/.bob/rules/$s.md\$|d" ~/.claude/CLAUDE.md
done
```

Windows（PowerShell）。ジャンクションは `cmd /c rmdir` で削除する（`Remove-Item -Recurse` をジャンクションに使うと、PowerShell のバージョンによってはリンク先の中身まで消えるため）。

```powershell
$enc = New-Object System.Text.UTF8Encoding $false
$md = "$HOME\.claude\CLAUDE.md"
foreach ($s in "latex-ppt-slide", "typst-fletcher-diagram") {
  cmd /c rmdir "$HOME\.claude\skills\$s"
  cmd /c rmdir "$HOME\.gemini\config\skills\$s"
  Remove-Item -Recurse -Force "$HOME\.bob\skills\$s"
  # 共通指示ファイル（手順 5 を実施した場合）
  Remove-Item -Force "$HOME\.bob\rules\$s.md" -ErrorAction SilentlyContinue
  if (Test-Path $md) {
    $kept = [IO.File]::ReadAllLines($md) | Where-Object { $_ -ne "@~/.bob/rules/$s.md" }
    [IO.File]::WriteAllText($md, (($kept -join "`n") + "`n"), $enc)
  }
}
```

## このリポジトリ自体を編集する場合

- スキルの内容を変更するときは `SKILL.md` を編集する。frontmatter の `name` はディレクトリ名（`latex-ppt-slide`）と一致させたままにする。
- 導入手順を変更した場合は、`README.md` の「インストール」節とこのファイルの両方を更新する。macOS と Windows の両方のコマンドをそろえて直す。
- `assets/pptslide.sty` / `assets/slides-template.tex` を変更したら、`scripts/doctor.py` で試しビルドが通ることと、`scripts/build.py` で生成した PNG の見た目を確認する。マクロを追加・変更した場合は `SKILL.md` の「3. テンプレート」と `references/components.md` も更新する。
- `scripts/*.py` は Python 3.9 以降の標準ライブラリだけで書き、macOS / Windows / Linux で動くようにする。パスは `os.path` で組み立て、外部コマンドは `subprocess` にリストで渡す（`shell=True` を使わない）。出力はパイプ時に UTF-8 にする（各スクリプトの `setup_stdout()` を参照）。
- スクリプトの実行のために Python の仮想環境は用意しない。標準ライブラリだけで書いているので不要であり、利用者やエージェントに仮想環境の作成や `pip install` を求めない。外部パッケージが必要になった場合は、uv（スクリプト内に依存を書く PEP 723 と `uv run`）への移行を検討する。
- `scripts/*.py` と `.github/scripts/*.py` には型ヒントを付け、`mypy --strict --python-version 3.9` が通るようにする（CI で確認している。`from __future__ import annotations` を使えば、3.9 でも `list[str]` や `str | None` と書ける）。
- 改行コードは `.gitattributes` で LF に統一している。
- `AGENTS.md` は 24,000 バイト以内に収める（Antigravity CLI はこれを超えるルールファイルを切り詰める）。
- `AGENTS.md` / `CLAUDE.md` では、引用ブロック（`>`）や入れ子の箇条書き、箇条書きの中のコードブロックを使わない（IBM Bob の読み込み時に `[ImportProcessor] Could not find child token in parent raw content` というエラーが出るため）。
