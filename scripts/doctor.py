#!/usr/bin/env python3
"""latex-ppt-slide スキルの依存ツールを確認し、雛形を試しにビルドする。

使い方: python3 doctor.py（Windows では python doctor.py または py -3 doctor.py）
終了コード: 0 すべて OK / 1 不足あり（インストール方法を表示）
確認するだけで、インストールや設定の変更は行わない。
子スキル typst-fletcher-diagram が隣にあれば、その doctor.py も続けて実行する。
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
SKILL_DIR = os.path.dirname(SCRIPTS)
sys.path.insert(0, SCRIPTS)
sys.dont_write_bytecode = True  # スキルのディレクトリに __pycache__ を作らない
import build  # noqa: E402  TeX の PATH 補完を共用する

TEX_FILES = ("beamer.cls", "luatexja-preset.sty", "tcolorbox.sty", "booktabs.sty", "kvoptions.sty",
             "HaranoAjiGothic-Regular.otf")
HINTS: dict[str, dict[str, str]] = {
    "lualatex": {"darwin": "brew install --cask mactex-no-gui",
                 "win32": "https://tug.org/texlive/windows.html の install-tl-windows.exe で TeX Live を導入",
                 "linux": "sudo apt install texlive-luatex texlive-lang-japanese texlive-latex-extra"},
    "texmf": {"darwin": "sudo tlmgr install <パッケージ名>", "win32": "tlmgr install <パッケージ名>",
              "linux": "sudo tlmgr install <パッケージ名>"},
    "png": {"darwin": "brew install poppler",
            "win32": "TeX Live 付属の rungs が通常は使える。無ければ Ghostscript（https://ghostscript.com/releases/）を導入",
            "linux": "sudo apt install poppler-utils"},
}


def hint(key: str) -> str:
    table = HINTS[key]
    return table.get(sys.platform, table["linux"])


def first_line(cmd: list[str], pattern: str | None = None) -> str:
    """コマンドの出力の1行目（pattern を含む行があればその行）を返す。"""
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    lines = p.stdout.decode("utf-8", errors="replace").strip().splitlines()
    if pattern:
        lines = [l for l in lines if pattern in l] or lines
    return lines[0] if lines else ""


def check_tex(missing: list[str]) -> None:
    had_path = shutil.which("lualatex") is not None
    if not build.ensure_tex_on_path():
        print(f"  NG  {'lualatex':<10} 未導入（{hint('lualatex')}）")
        missing.append("lualatex")
        return
    if not had_path:
        print("（注意）このシェルの PATH に TeX の bin ディレクトリが無いため、補って確認します")
    print(f"  OK  {'lualatex':<10} {first_line(['lualatex', '--version'])}")
    for f in TEX_FILES:
        found = subprocess.run(["kpsewhich", f], stdout=subprocess.PIPE).stdout.strip()
        if found:
            print(f"  OK  {'texmf':<10} {f}")
        else:
            print(f"  NG  {'texmf':<10} {f} が見つかりません（{hint('texmf')}）")
            missing.append(f)
    if shutil.which("latexmk"):
        print(f"  OK  {'latexmk':<10} {first_line(['latexmk', '-v'], 'Version')}")
    else:
        print(f"  --  {'latexmk':<10} 未導入（無くても lualatex を2回実行してビルドできる）")


def check_png(missing: list[str]) -> None:
    tools = [("pdftoppm", ["-v"]), ("gs", ["--version"])]
    if sys.platform == "win32":  # rungs は Windows 版 TeX Live に同梱の Ghostscript を呼ぶ
        tools += [("gswin64c", ["--version"]), ("gswin32c", ["--version"]), ("rungs", ["--version"])]
    for cmd, args in tools:
        if shutil.which(cmd):
            print(f"  OK  {'png':<10} {cmd} {first_line([cmd, *args])}")
            return
    print(f"  NG  {'png':<10} PDF → PNG 変換ツールなし（{hint('png')}）")
    missing.append("pdftoppm/ghostscript")


def smoke_test() -> bool:
    print("== latex-ppt-slide: 雛形のビルド")
    tmp = tempfile.mkdtemp()
    try:
        shutil.copy(os.path.join(SKILL_DIR, "assets", "pptslide.sty"), tmp)
        shutil.copy(os.path.join(SKILL_DIR, "assets", "slides-template.tex"), os.path.join(tmp, "slides.tex"))
        p = subprocess.run([sys.executable, os.path.join(SCRIPTS, "build.py"), "--no-preview",
                            os.path.join(tmp, "slides.tex")], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        out = p.stdout.decode("utf-8", errors="replace")
        # 雛形は図が未生成なのでプレースホルダの警告が出る。それ以外の警告があれば NG とする
        others = [l for l in out.splitlines()
                  if re.match(r"^  p\.\d+: ", l) and "Package pptslide Warning: Figure" not in l]
        if p.returncode == 0 or (p.returncode == 2 and not others):
            print("  OK  assets/slides-template.tex をビルドできました")
            return True
        for line in out.splitlines():
            print(f"      {line}")
        print("!! 雛形のビルドに失敗しました")
        return False
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main() -> int:
    build.setup_stdout()
    missing: list[str] = []
    print("== latex-ppt-slide: 依存ツール")
    print(f"  OK  {'python':<10} {sys.version.split()[0]}")
    check_tex(missing)
    check_png(missing)

    ok = True
    if missing:
        print("!! 不足: " + " ".join(missing))
        ok = False
    else:
        ok = smoke_test()

    print()
    child = os.path.join(SKILL_DIR, "..", "typst-fletcher-diagram", "scripts", "doctor.py")
    if os.path.isfile(child):
        sys.stdout.flush()
        ok = subprocess.run([sys.executable, child]).returncode == 0 and ok
    else:
        print(f"!! 子スキル typst-fletcher-diagram が {os.path.dirname(SKILL_DIR)} に見つかりません（2つのスキルはセットで導入する）")
        ok = False
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
