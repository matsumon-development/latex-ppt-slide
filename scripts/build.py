#!/usr/bin/env python3
"""slides.tex をビルドし、はみ出し警告の抽出と PNG 化を行う（latex-ppt-slide スキル）。

使い方:
  python3 build.py [--dpi N] [--no-preview] <slides.tex>   ビルド → 警告の一覧 → PNG 化
  python3 build.py --clean <slides.tex>                     補助ファイルと preview_page-*.png を削除
  （Windows では python3 の代わりに python または py -3）

終了コード:
  0  ビルド成功・警告なし
  1  ビルド失敗（エラー内容を表示）
  2  ビルド成功・要確認の警告あり（はみ出し・図の欠落・グリフ欠落）
  64 引数の誤り

Python 3.9 以降の標準ライブラリだけで動く（macOS / Windows / Linux）。
"""
from __future__ import annotations

import argparse
import glob
import io
import os
import re
import shutil
import subprocess
import sys
from typing import Sequence

AUX_EXTS = ("aux", "log", "nav", "out", "snm", "toc", "vrb", "fls", "fdb_latexmk", "synctex.gz")


def setup_stdout() -> None:
    # パイプ出力（エージェントが読む場合）は UTF-8 にする。Windows の既定（cp932）だと文字化けするため
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, io.TextIOWrapper) and not stream.isatty():
            stream.reconfigure(encoding="utf-8", errors="replace")


def tex_bin_candidates() -> list[str]:
    """PATH に lualatex が無いときに探す、TeX Live / MacTeX の bin ディレクトリ。新しい年を優先する。"""
    if sys.platform == "win32":
        pats = [r"C:\texlive\*\bin\windows", r"C:\texlive\*\bin\win64", r"C:\texlive\*\bin\win32"]
    elif sys.platform == "darwin":
        pats = ["/Library/TeX/texbin", "/usr/local/texlive/*/bin/*"]
    else:
        pats = ["/usr/local/texlive/*/bin/*"]
    found: list[str] = []
    for pat in pats:
        found += sorted(glob.glob(pat), reverse=True)
    return [d for d in found if os.path.isdir(d)]


def ensure_tex_on_path() -> bool:
    if shutil.which("lualatex"):
        return True
    for d in tex_bin_candidates():
        if shutil.which("lualatex", path=d):
            os.environ["PATH"] = d + os.pathsep + os.environ.get("PATH", "")
            return True
    return False


def run(cmd: Sequence[str], cwd: str) -> int:
    return subprocess.run(cmd, cwd=cwd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode


def read_log(path: str) -> list[str]:
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read().splitlines()


def print_errors(log: list[str]) -> None:
    err = re.compile(r"^!|^[^ ]*:\d+: ")
    shown = 0
    i = 0
    while i < len(log) and shown < 40:
        if err.search(log[i]):
            for line in log[i:i + 5]:
                print(f"  {line}")
                shown += 1
            print("  --")
            i += 5
        else:
            i += 1


WARN = re.compile(
    r"^(Overfull \\[hv]box|LaTeX Warning: File .* not found|Package pptslide Warning: Figure|Missing character:)"
)
# ページ出力の印（"[3]" や "[3{...}]"、行末の "[3"）
PAGE_MARK = re.compile(r"(?:^|[^A-Za-z0-9\\])\[(\d+)(?=[\]{ ]|$)")


def collect_warnings(log: list[str]) -> list[str]:
    """ログを先頭から読み、各警告がどのページで出たかを推定する。
    警告はそのページの出力（"[<番号>"）より前に出るため「直前のページ番号 + 1」とする。"""
    page = 0
    seen: set[str] = set()
    out: list[str] = []
    for line in log:
        if WARN.search(line):
            msg = line.rstrip()
            if not (msg.startswith("Missing character:") and msg in seen):
                seen.add(msg)
                out.append(f"  p.{page + 1}: {msg}")
        for m in PAGE_MARK.finditer(line):
            n = int(m.group(1))
            if n == page + 1:
                page = n
    return out


def page_count(log: list[str]) -> str:
    for line in reversed(log):
        m = re.search(r"Output written on .*\((\d+) pages?", line)
        if m:
            return m.group(1)
    return "?"


def render_previews(pdf: str, dpi: int, cwd: str) -> list[str] | None:
    """PDF を preview_page-<n>.png に変換する。Poppler → Ghostscript → TeX Live 付属の rungs の順に探す。
    rungs は Windows 版 TeX Live に同梱の Ghostscript を呼ぶ。macOS / Linux の rungs は gs を呼ぶだけなので使わない。"""
    for f in glob.glob(os.path.join(cwd, "preview_page-*.png")):
        os.remove(f)
    if shutil.which("pdftoppm"):
        cmd = ["pdftoppm", "-png", "-r", str(dpi), pdf, "preview_page"]
    else:
        candidates = ("gswin64c", "gswin32c", "gs", "rungs") if sys.platform == "win32" else ("gs",)
        gs = next((g for g in candidates if shutil.which(g)), None)
        if gs is None:
            return None
        cmd = [gs, "-q", "-dSAFER", "-dBATCH", "-dNOPAUSE", "-sDEVICE=png16m", f"-r{dpi}",
               "-dTextAlphaBits=4", "-dGraphicsAlphaBits=4", "-sOutputFile=preview_page-%d.png", pdf]
    if run(cmd, cwd) != 0:
        return None

    def num(p: str) -> int:
        m = re.search(r"-(\d+)\.png$", p)
        return int(m.group(1)) if m else 0

    pngs = sorted(glob.glob(os.path.join(cwd, "preview_page-*.png")), key=num)
    return pngs or None  # 変換コマンドが成功を返しても PNG が無ければ失敗とする


def main() -> None:
    setup_stdout()
    ap = argparse.ArgumentParser(description="slides.tex をビルドし、はみ出し警告の抽出と PNG 化を行う")
    ap.add_argument("tex", help="ビルドする .tex ファイル")
    ap.add_argument("--dpi", type=int, default=150, help="プレビュー PNG の解像度（既定 150）")
    ap.add_argument("--no-preview", action="store_true", help="PNG 化しない")
    ap.add_argument("--clean", action="store_true", help="補助ファイルと preview_page-*.png を削除する")
    try:
        args = ap.parse_args()
    except SystemExit as e:
        sys.exit(0 if e.code == 0 else 64)

    if not os.path.isfile(args.tex):
        print(f"ファイルが見つかりません: {args.tex}", file=sys.stderr)
        sys.exit(64)
    cwd = os.path.dirname(os.path.abspath(args.tex))
    base = os.path.splitext(os.path.basename(args.tex))[0]

    if args.clean:
        for ext in AUX_EXTS:
            p = os.path.join(cwd, f"{base}.{ext}")
            if os.path.exists(p):
                os.remove(p)
        for f in glob.glob(os.path.join(cwd, "preview_page-*.png")):
            os.remove(f)
        print(f"削除しました: {base} の補助ファイル、preview_page-*.png")
        sys.exit(0)

    if not ensure_tex_on_path():
        print("lualatex が見つかりません（TeX Live / MacTeX を導入してください）", file=sys.stderr)
        sys.exit(1)

    # 警告を1行で読めるよう、ログの折り返しを無効にする
    os.environ["max_print_line"] = "100000"
    opts = ["-interaction=nonstopmode", "-halt-on-error", "-file-line-error"]
    print(f"== ビルド: {base}.tex")
    if shutil.which("latexmk"):
        status = run(["latexmk", "-lualatex", *opts, f"{base}.tex"], cwd)
    else:
        # latexmk が無い場合は、総ページ数を確定させるため2回実行する
        status = run(["lualatex", *opts, f"{base}.tex"], cwd)
        if status == 0:
            status = run(["lualatex", *opts, f"{base}.tex"], cwd)

    pdf = os.path.join(cwd, f"{base}.pdf")
    log = read_log(os.path.join(cwd, f"{base}.log"))
    if status != 0 or not os.path.exists(pdf):
        print(f"!! ビルド失敗。{base}.log のエラー箇所:")
        print_errors(log)
        sys.exit(1)
    print(f"OK: {base}.pdf（{page_count(log)} ページ）")

    warnings = collect_warnings(log)
    if warnings:
        print("!! 要確認の警告（ページ番号は推定）:")
        print("\n".join(warnings))
        print("   Overfull \\vbox = 縦のはみ出し、Overfull \\hbox = 横のはみ出し、Missing character = 豆腐（□）")
        result = 2
    else:
        print("警告なし（はみ出し・図の欠落・グリフ欠落）")
        result = 0

    if not args.no_preview:
        pngs = render_previews(pdf, args.dpi, cwd)
        if pngs is None:
            print("!! PNG 化できません。Poppler（pdftoppm）か Ghostscript を導入してください", file=sys.stderr)
            sys.exit(1)
        print("== プレビュー（すべて開いて視覚チェックする）:")
        for p in pngs:
            print(f"  {p}")

    sys.exit(result)


if __name__ == "__main__":
    main()
