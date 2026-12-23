"""PDF → PNG 変換のフォールバックを検証する（CI 用）。

pdftoppm と Ghostscript を「見つからない」扱いにして build.render_previews を呼び、
TeX Live 付属の rungs で PNG 化できることを確かめる。
使い方: python test_png_fallback.py <latex-ppt-slide のパス>
"""
from __future__ import annotations

import io
import os
import shutil
import subprocess
import sys
import tempfile


def main() -> None:
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if sys.platform != "win32":
        print("rungs を使うのは Windows だけなので、スキップします")
        return
    skill = os.path.abspath(sys.argv[1])
    sys.path.insert(0, os.path.join(skill, "scripts"))
    sys.dont_write_bytecode = True
    import build  # scripts/build.py（型チェック時は MYPYPATH=scripts で解決する）

    if not build.ensure_tex_on_path():
        sys.exit("!! FAIL: lualatex が見つかりません")
    real_which = shutil.which
    hidden = {"pdftoppm", "gs", "gswin64c", "gswin32c"}
    def fake_which(cmd: str, mode: int = os.F_OK | os.X_OK, path: str | None = None) -> str | None:
        return None if cmd in hidden else real_which(cmd, mode, path)

    # build.py が使う shutil.which を差し替える（build.shutil は同じ shutil モジュール）
    setattr(shutil, "which", fake_which)
    print(f"rungs: {real_which('rungs')}")

    work = tempfile.mkdtemp()
    shutil.copy(os.path.join(skill, "assets", "pptslide.sty"), work)
    shutil.copy(os.path.join(skill, "assets", "slides-template.tex"), os.path.join(work, "slides.tex"))
    p = subprocess.run([sys.executable, os.path.join(skill, "scripts", "build.py"), "--no-preview",
                        os.path.join(work, "slides.tex")])
    if p.returncode not in (0, 2):
        sys.exit(f"!! FAIL: ビルド失敗（終了コード {p.returncode}）")
    pngs = build.render_previews(os.path.join(work, "slides.pdf"), 40, work)
    print(f"PNG: {pngs}")
    if not pngs or len(pngs) != 7:
        sys.exit("!! FAIL: rungs で 7 枚の PNG を作れませんでした")
    shutil.rmtree(work, ignore_errors=True)
    print("rungs による PNG 化に成功しました")


if __name__ == "__main__":
    main()
