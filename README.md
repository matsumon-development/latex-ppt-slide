# latex-ppt-slide

IBM Bob / Claude Code / Antigravity CLI 用のスキルです。LuaLaTeX (Beamer) を使って、学術論文調ではない **PowerPoint 風のビジネス・技術プレゼンテーション（16:9 PDF）** を生成・ビルドし、PNG 化して視覚的にレイアウトを検証します。

- 章ラベル ＋ タイトル ＋ 結論リード文の3層ヘッダ
- フラットカード（`pptcard`）・KPI ボックス（`\kpibox`）などのコンポーネント
- 情報密度・余白・3色ルールによるオーバーフロー防止
- アーキテクチャ図は子スキル [typst-fletcher-diagram](https://github.com/matsumon-development/typst-fletcher-diagram) に委譲してベクター PDF で埋め込み

## 前提となるツール

スキルを使う前に、次のツールが必要です。入っていないものはインストールしてください（導入後は `doctor.py` で確認できます。「インストール」の節を参照）。

| ツール | 用途 | macOS | Windows |
| --- | --- | --- | --- |
| Git | スキルの clone・更新 | `xcode-select --install` | `winget install --id Git.Git` |
| Python 3.9 以降 | スクリプト（`init.py` / `build.py` / `doctor.py`）の実行。標準ライブラリのみ使用し、仮想環境や `pip install` は不要 | `xcode-select --install`（標準の `python3` は 3.9） | `winget install --id Python.Python.3.12` |
| TeX Live（LuaLaTeX） | スライドのビルド | `brew install --cask mactex-no-gui` | [install-tl-windows.exe](https://tug.org/texlive/windows.html) |
| [Typst](https://github.com/typst/typst) | 子スキルでの図の生成（PNG 化も含む） | `brew install typst` | `winget install --id Typst.Typst` |
| Poppler（`pdftoppm`）または Ghostscript | PDF → PNG 変換（視覚チェック） | `brew install poppler` | 不要（TeX Live 付属の `rungs` を使う） |
| 日本語フォント | 図の日本語表示 | 不要（ヒラギノ角ゴが標準） | 不要（Yu Gothic が標準） |

- **TeX Live の中身**: `luatexja`・原ノ味フォント・`beamer`・`tcolorbox`・`booktabs`・`kvoptions`・`latexmk` を使います。MacTeX や TeX Live の標準インストールにはすべて含まれます。容量を絞ってインストールした場合は、`doctor.py` が足りないものを表示します。
- **インストールの前提**: macOS の `brew` には [Homebrew](https://brew.sh/) が、Windows の `winget` には App Installer が必要です（winget は Windows 10 / 11 に標準で入っています）。
- **自分で実行が必要なもの**: MacTeX は `sudo` が必要なため、エージェントからはインストールできません。自分のターミナルで実行してください。Windows の TeX Live もインストーラーを自分で操作します。
- **ネットワーク**: 初めて図をビルドするときに、Typst が Fletcher パッケージをダウンロードします。

```bash
# Ubuntu / Debian
sudo apt install -y texlive-luatex texlive-lang-japanese texlive-latex-extra \
  texlive-pictures texlive-fonts-recommended poppler-utils fonts-noto-cjk
# Typst: https://github.com/typst/typst/releases
```

詳しい導入手順・トラブルシューティングは [general-presentation の README](https://github.com/matsumon-development/general-presentation#環境構築) を参照してください。

## インストール

図の生成に子スキル `typst-fletcher-diagram` を使うため、**必ず両方を同じ場所に導入してください**。

### Claude Code / IBM Bob にセットアップを任せる

このリポジトリには、セットアップ手順をエージェント向けに書いた `AGENTS.md`（IBM Bob と Antigravity CLI が自動で読み込む）と `CLAUDE.md`（Claude Code が自動で読み込む。中身は `AGENTS.md` を取り込むだけ）があります。

```bash
git clone https://github.com/matsumon-development/latex-ppt-slide.git
cd latex-ppt-slide
claude   # Claude Code の場合。IBM Bob の場合はこのフォルダを Bob で開く
```

開いたら「セットアップして」と依頼すると、エージェントが以下を行います。既存ファイルの上書き、ツールのインストール、削除の前には確認を求めます。

1. `~/.bob/skills/` への clone と、`~/.claude/skills/` へのシンボリックリンク作成
2. 依存ツール（Python / LuaLaTeX / Typst / PNG 変換ツール）の確認と、不足している場合のインストール提案
3. 一時ディレクトリでのビルドによる動作確認
4. （任意）全プロジェクト共通の指示ファイルへの、スキルを使う場面の登録（Bob: `~/.bob/rules/<スキル名>.md`、Claude Code: `~/.claude/CLAUDE.md` から `@~/.bob/rules/<スキル名>.md` で取り込み）

clone したこのフォルダは、セットアップが終われば削除してかまいません（実体は `~/.bob/skills/` にあります）。
手動で導入する場合は、以下の手順を参照してください。

### グローバルに導入する（全プロジェクト共通・IBM Bob + Claude Code + Antigravity CLI）

macOS / Windows のすべてのプロジェクトで、IBM Bob・Claude Code・Antigravity CLI から使えるようにする手順です。Windows では `~` を `%USERPROFILE%`（PowerShell では `$HOME`）に読み替えてください。

| ツール | グローバルなスキル置き場 |
| --- | --- |
| IBM Bob | `~/.bob/skills/<スキル名>/SKILL.md` |
| Claude Code | `~/.claude/skills/<スキル名>/SKILL.md` |
| Antigravity CLI（`agy`） | `~/.gemini/config/skills/<スキル名>/SKILL.md` |

実体は `~/.bob/skills/` に clone し、Claude Code と Antigravity CLI 側にはそこへのシンボリックリンク（Windows ではジャンクション）を張ります（Claude Code はスキルディレクトリのシンボリックリンクに対応しています）。
実体が1か所なので、更新は `git pull` 1回ですべてに反映されます。

#### 1. 導入

macOS:

```bash
mkdir -p ~/.bob/skills ~/.claude/skills ~/.gemini/config/skills

for s in latex-ppt-slide typst-fletcher-diagram; do
  # IBM Bob: 実体を clone
  [ -d ~/.bob/skills/$s ] || git clone https://github.com/matsumon-development/$s.git ~/.bob/skills/$s
  # Claude Code / Antigravity CLI: シンボリックリンクを作成
  for d in ~/.claude/skills ~/.gemini/config/skills; do
    [ -e $d/$s ] || ln -s ~/.bob/skills/$s $d/$s
  done
done
```

Windows（PowerShell）。Git Bash の `ln -s` はリンクではなくコピーを作るため、管理者権限が不要なジャンクションを使います。

```powershell
$links = "$HOME\.claude\skills", "$HOME\.gemini\config\skills"
New-Item -ItemType Directory -Force "$HOME\.bob\skills", $links[0], $links[1] | Out-Null
foreach ($s in "latex-ppt-slide", "typst-fletcher-diagram") {
  # IBM Bob: 実体を clone
  if (-not (Test-Path "$HOME\.bob\skills\$s")) { git clone "https://github.com/matsumon-development/$s.git" "$HOME\.bob\skills\$s" }
  # Claude Code / Antigravity CLI: ジャンクションを作成
  foreach ($d in $links) {
    if (-not (Test-Path "$d\$s")) { New-Item -ItemType Junction -Path "$d\$s" -Target "$HOME\.bob\skills\$s" | Out-Null }
  }
}
```

#### 2. 確認

```bash
ls -l ~/.bob/skills ~/.claude/skills
cat ~/.claude/skills/latex-ppt-slide/SKILL.md | head -5   # リンク経由で読めること
python3 ~/.bob/skills/latex-ppt-slide/scripts/doctor.py  # 依存ツールの確認と試しビルド（Windows: python "$HOME\.bob\skills\latex-ppt-slide\scripts\doctor.py"）
```

- **IBM Bob**: 任意のプロジェクトで新しいタスクを開始し、「使い方」にある依頼をして `latex-ppt-slide` スキルが使われることを確認します（使われない場合は Bob を再起動）。
- **Claude Code**: 新しいセッションを開始し、`/latex-ppt-slide` が補完候補に出ることを確認します。起動中のセッションで反映されない場合は `/reload-skills` を実行します。

- **Antigravity CLI**: 新しいセッションを開始します。サンドボックスがワークスペースの外を読み書きできないため、スキルのスクリプト（`~/.bob/skills`）と LuaLaTeX のフォントキャッシュ（macOS: `~/Library/texlive`、Windows: `~/.texlive<年>`）を `--add-dir` で許可して起動してください。毎回指定するのが手間なら、シェルのエイリアス（PowerShell では `$PROFILE` の関数）にします。初回の図のビルドでは Fletcher のダウンロードにネットワークが必要なので、1回だけサンドボックス外での実行を許可するか、先に `doctor.py` を実行しておきます。

```bash
agy --add-dir ~/.bob/skills --add-dir ~/Library/texlive   # macOS
```

```powershell
agy --add-dir "$HOME\.bob\skills" --add-dir "$HOME\.texlive2026"   # Windows（未検証）
```

#### 3. 更新

Windows（PowerShell）では `git -C "$HOME\.bob\skills\<スキル名>" pull --ff-only` です。

```bash
for s in latex-ppt-slide typst-fletcher-diagram; do git -C ~/.bob/skills/$s pull --ff-only; done
```

#### 4. アンインストール

Windows の場合のコマンド（ジャンクションの安全な削除方法を含む）は [AGENTS.md](AGENTS.md) の「更新・アンインストール」を参照してください。

```bash
for s in latex-ppt-slide typst-fletcher-diagram; do
  rm ~/.claude/skills/$s ~/.gemini/config/skills/$s   # シンボリックリンクのみ削除
  rm -rf ~/.bob/skills/$s
done
```

#### 5. 共通指示ファイルへの登録（任意）

スキルが確実に選ばれるよう、全プロジェクト共通の指示ファイルに、スキルを使う場面を書いておけます。IBM Bob は `~/.bob/rules/` 配下の `.md` を、Claude Code は `~/.claude/CLAUDE.md` を、すべてのプロジェクトで読み込みます。
実体を `~/.bob/rules/<スキル名>.md` に置き、`~/.claude/CLAUDE.md` に `@~/.bob/rules/<スキル名>.md` の1行を追記すると、両方から同じ内容が読み込まれます。
具体的なコマンドとファイルの内容は、[AGENTS.md](AGENTS.md) の「5. 共通指示ファイルの設定」を参照してください。

#### 補足

- **プロジェクトにも同じ名前のスキルがある場合**: IBM Bob はプロジェクト（`.bob/skills/`）側を、Claude Code は個人（`~/.claude/skills/`）側を優先します。プロジェクトで submodule として固定したバージョンを使いたい場合は、Claude Code ではグローバル側が使われる点に注意してください。
- **会社支給の Mac で GitHub に接続できない場合**: プロキシ設定（`git config --global http.proxy ...`）が必要か、社内の情報システム部門に確認してください。公開リポジトリなので、clone に GitHub の認証は不要です。
- **シンボリックリンクを使えない・使いたくない場合**: Claude Code 側にも直接 clone してください（`git clone https://github.com/matsumon-development/<スキル名>.git ~/.claude/skills/<スキル名>`）。この場合、更新はそれぞれで `git pull` します。

### プロジェクト単位で導入する（IBM Bob）

特定のプロジェクトでだけ使う場合は、プロジェクトの `.bob/skills/` に配置します。Claude Code で使う場合は `.bob` を `.claude` に読み替えてください。

```bash
git submodule add https://github.com/matsumon-development/latex-ppt-slide.git .bob/skills/latex-ppt-slide
git submodule add https://github.com/matsumon-development/typst-fletcher-diagram.git .bob/skills/typst-fletcher-diagram
```

## 使い方

IBM Bob / Claude Code に次のように依頼すると、このスキルが使われます。

- 「このメモをもとにスライドを作って」
- 「プレゼン資料を LaTeX で作成して」
- 「Beamer でパワポ風の資料にして」

成果物は作業ディレクトリの `slides.tex` / `slides.pdf` / `pptslide.sty`（スタイル。`slides.tex` のビルドに必要）/ `figures/` です。

## ファイル構成

```
latex-ppt-slide/
├── SKILL.md                  # スキル本体（原則・ワークフロー・判断基準）
├── assets/
│   ├── pptslide.sty          # プリアンブル一式（色・ヘッダ・フッター・pptcard・kpibox など）
│   └── slides-template.tex   # 表紙と各レイアウトパターンのサンプルフレーム
├── scripts/
│   ├── init.py               # テンプレートのコピー（既存のファイルは上書きしない）
│   ├── build.py              # ビルド → はみ出し警告の抽出 → PNG 化（--clean で後片付け）
│   └── doctor.py             # 依存ツールの確認と雛形の試しビルド
└── references/
    └── components.md         # マクロ・色・寸法・パターン別のポイント
```

エージェントはテンプレートを作業ディレクトリにコピーして書き換えるため、プリアンブルを毎回書き起こしません。環境の確認は次のコマンドで行えます。

```bash
python3 ~/.bob/skills/latex-ppt-slide/scripts/doctor.py                 # macOS / Linux
python "$HOME\.bob\skills\latex-ppt-slide\scripts\doctor.py"     # Windows（PowerShell）
```

## License

[MIT](LICENSE)
