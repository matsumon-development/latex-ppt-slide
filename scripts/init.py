#!/usr/bin/env python3
"""テンプレートを作業ディレクトリにコピーする（latex-ppt-slide スキル）。

使い方:
  python3 init.py [<slides.tex>]     既定は ./slides.tex
  （Windows では python3 の代わりに python または py -3）

- pptslide.sty: slides.tex と同じディレクトリにコピーする。既にあって内容が古い場合は最新版で置き換える
  （pptslide.sty は編集しない前提のファイル）。
- slides.tex: slides-template.tex をコピーする。既にある場合は上書きしない。
"""
from __future__ import annotations

import filecmp
import io
import os
import shutil
import sys

ASSETS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, io.TextIOWrapper) and not stream.isatty():
            stream.reconfigure(encoding="utf-8", errors="replace")
    if len(sys.argv) > 2 or (len(sys.argv) == 2 and sys.argv[1].startswith("-")):
        print(__doc__)
        return 64
    tex = os.path.abspath(sys.argv[1] if len(sys.argv) == 2 else "slides.tex")
    work = os.path.dirname(tex)
    os.makedirs(work, exist_ok=True)

    sty_src, sty = os.path.join(ASSETS, "pptslide.sty"), os.path.join(work, "pptslide.sty")
    if not os.path.exists(sty):
        shutil.copyfile(sty_src, sty)
        print(f"コピーしました: {sty}")
    elif not filecmp.cmp(sty_src, sty, shallow=False):
        shutil.copyfile(sty_src, sty)
        print(f"最新版で置き換えました: {sty}")
    else:
        print(f"最新です: {sty}")

    if os.path.exists(tex):
        print(f"既にあるので上書きしません: {tex}")
    else:
        shutil.copyfile(os.path.join(ASSETS, "slides-template.tex"), tex)
        print(f"コピーしました: {tex}（雛形。内容に合わせて書き換える）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
