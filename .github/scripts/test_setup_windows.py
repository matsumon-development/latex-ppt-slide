"""AGENTS.md の Windows（PowerShell）用コマンドを、書かれているとおりに実行して検証する（CI 用・Windows 専用）。

使い方: python test_setup_windows.py <AGENTS.md> <スキル名>=<チェックアウト先> [...]

- 各スキルのチェックアウトを ~/.bob/skills/<スキル名> にコピーしてから手順を実行する
  （手順 2 の git clone は「存在しない場合だけ」なので、検証対象のブランチがそのまま使われる）。
- PowerShell は Windows 標準の Windows PowerShell 5.1（powershell.exe）で実行する。
"""
from __future__ import annotations

import io
import os
import shutil
import subprocess
import sys
import tempfile
from typing import Callable, NoReturn, Optional

HOME = os.path.expanduser("~")
BOB = os.path.join(HOME, ".bob")
CLAUDE = os.path.join(HOME, ".claude")
# Claude Code と Antigravity CLI のスキル置き場（どちらも ~/.bob/skills へのジャンクション）
LINK_DIRS = {"~/.claude/skills": os.path.join(CLAUDE, "skills"),
             "~/.gemini/config/skills": os.path.join(HOME, ".gemini", "config", "skills")}
SEED = "# 既存の個人設定（変更されないこと）"


def extract_blocks(path: str) -> list[tuple[str, str]]:
    """(見出し, 本文) のリストを AGENTS.md 内の順で返す。"""
    heading = ""
    blocks: list[tuple[str, str]] = []
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    i = 0
    fence = False
    while i < len(lines):
        if lines[i].startswith("#") and not fence:
            heading = lines[i].lstrip("#").strip()
        if lines[i].startswith("```") and lines[i].strip() != "```powershell":
            fence = not fence  # bash などのコードブロック内の "#" 行を見出しと誤認しない
        if lines[i].strip() == "```powershell":
            body: list[str] = []
            i += 1
            while lines[i].strip() != "```":
                body.append(lines[i])
                i += 1
            blocks.append((heading, "\n".join(body)))
        i += 1
    return blocks


def run_ps(title: str, body: str) -> None:
    print(f"\n===== {title} =====", flush=True)
    print(body, flush=True)
    print("----- 出力 -----", flush=True)
    script = "$ErrorActionPreference = 'Stop'\n$global:LASTEXITCODE = 0\n" + body + \
             "\nif ($LASTEXITCODE) { exit $LASTEXITCODE }\n"
    fd, path = tempfile.mkstemp(suffix=".ps1")
    os.close(fd)
    # Windows PowerShell 5.1 は BOM の無い UTF-8 を ANSI として読むため、BOM 付きで書く
    with open(path, "w", encoding="utf-8-sig", newline="\r\n") as f:
        f.write(script)
    p = subprocess.run(["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", path])
    os.remove(path)
    if p.returncode != 0:
        fail(f"{title} が終了コード {p.returncode} で失敗しました")


def fail(msg: str) -> NoReturn:
    print(f"\n!! FAIL: {msg}", flush=True)
    sys.exit(1)


def check(cond: bool, msg: str) -> None:
    print(f"  {'OK' if cond else 'NG'}  {msg}", flush=True)
    if not cond:
        fail(msg)


def is_junction(path: str) -> bool:
    isjunction: Optional[Callable[[str], bool]] = getattr(os.path, "isjunction", None)  # Python 3.12+
    if isjunction is not None:
        return isjunction(path)
    attrs: int = getattr(os.lstat(path), "st_file_attributes", 0)  # Windows のみの属性
    return bool(attrs & 0x400) and not os.path.islink(path)


def read_bytes(path: str) -> bytes:
    with open(path, "rb") as f:
        return f.read()


def find(blocks: list[tuple[str, str]], prefix: str, contains: str | None = None) -> tuple[str, str]:
    for h, b in blocks:
        if h.startswith(prefix) and (contains is None or contains in b):
            return h, b
    fail(f"AGENTS.md に「{prefix}」の PowerShell ブロックが見つかりません")


def main() -> None:
    # CI のコンソールは cp1252 などのことがあるので、日本語を出力できるよう UTF-8 にする
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, io.TextIOWrapper):
            stream.reconfigure(encoding="utf-8", errors="replace")
    agents = sys.argv[1]
    skills = dict(a.split("=", 1) for a in sys.argv[2:])
    blocks = extract_blocks(agents)
    print(f"PowerShell ブロック: {len(blocks)} 個")
    for h, _ in blocks:
        print(f"  - {h}")

    # 準備: 検証対象のブランチを導入先に置き、既存の個人設定を模した CLAUDE.md（末尾改行なし）を置く
    for name, src in skills.items():
        dst = os.path.join(BOB, "skills", name)
        shutil.rmtree(dst, ignore_errors=True)
        shutil.copytree(src, dst)
    os.makedirs(CLAUDE, exist_ok=True)
    with open(os.path.join(CLAUDE, "CLAUDE.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(SEED)

    for prefix in ("1. 事前確認", "2. スキルの導入", "3. 配置の確認", "4. 依存ツールの確認", "5-1.", "5-2.", "5-3."):
        run_ps(*find(blocks, prefix))
    run_ps("5-3.（2回目: 重複して追記されないこと）", find(blocks, "5-3.")[1])

    print("\n===== 導入結果の検証 =====")
    md = os.path.join(CLAUDE, "CLAUDE.md")
    text = read_bytes(md)
    check(not text.startswith(b"\xef\xbb\xbf"), "CLAUDE.md に BOM が付いていない")
    lines = text.decode("utf-8").split("\n")
    check(lines[0] == SEED, "CLAUDE.md の既存の行が残っている（末尾に改行が補われている）")
    check(text.endswith(b"\n"), "CLAUDE.md が改行で終わっている")
    for name in skills:
        for label, base in LINK_DIRS.items():
            link = os.path.join(base, name)
            check(is_junction(link), f"{label}/{name} がジャンクション")
            with open(os.path.join(link, "SKILL.md"), encoding="utf-8") as f:
                check(f"name: {name}" in f.read(), f"{label} のジャンクション経由で {name}/SKILL.md を読める")
        rule = os.path.join(BOB, "rules", f"{name}.md")
        data = read_bytes(rule)
        check(not data.startswith(b"\xef\xbb\xbf"), f"rules/{name}.md に BOM が付いていない")
        check(data.decode("utf-8").startswith(f"# {name} スキル"), f"rules/{name}.md の内容が正しい")
        check(lines.count(f"@~/.bob/rules/{name}.md") == 1, f"CLAUDE.md に {name} の取り込み行がちょうど1行ある")

    # ジャンクションの削除方法（cmd /c rmdir）がリンク先を消さないことを、別のダミーで確かめる
    print("\n===== ジャンクション削除の安全性 =====")
    tmp = tempfile.mkdtemp()
    target, junction = os.path.join(tmp, "target"), os.path.join(tmp, "link")
    os.makedirs(target)
    with open(os.path.join(target, "keep.txt"), "w") as f:
        f.write("keep")
    subprocess.run(["cmd", "/c", "mklink", "/J", junction, target], check=True, stdout=subprocess.DEVNULL)
    subprocess.run(["cmd", "/c", "rmdir", junction], check=True)
    check(not os.path.exists(junction), "cmd /c rmdir でジャンクションが消える")
    check(os.path.exists(os.path.join(target, "keep.txt")), "リンク先の中身は残る")
    shutil.rmtree(tmp)

    run_ps(*find(blocks, "更新・アンインストール", contains="rmdir"))
    print("\n===== アンインストール結果の検証 =====")
    for name in skills:
        for label, base in LINK_DIRS.items():
            check(not os.path.lexists(os.path.join(base, name)), f"{label}/{name} が消えている")
        check(not os.path.exists(os.path.join(BOB, "skills", name)), f"~/.bob/skills/{name} が消えている")
        check(not os.path.exists(os.path.join(BOB, "rules", f"{name}.md")), f"rules/{name}.md が消えている")
    after = read_bytes(md).decode("utf-8").split("\n")
    check(after[0] == SEED, "CLAUDE.md の既存の行は残っている")
    check(not any(l.startswith("@~/.bob/rules/") for l in after), "CLAUDE.md から取り込み行が消えている")
    print("\nすべての検証に成功しました")


if __name__ == "__main__":
    main()
