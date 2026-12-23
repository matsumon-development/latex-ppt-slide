"""テンプレートのコピーから図・スライドのビルドまでを通しで実行して検証する（CI 用・macOS / Windows / Linux）。

使い方: python test_e2e.py <latex-ppt-slide のパス> <typst-fletcher-diagram のパス>
空白を含む作業ディレクトリで、SKILL.md のワークフローどおりにスクリプトを実行する。
"""
from __future__ import annotations

import io
import os
import shutil
import subprocess
import sys
import tempfile
from typing import Sequence


def run(args: Sequence[str], expect: tuple[int, ...] = (0,)) -> str:
    print(f"\n$ {' '.join(args)}", flush=True)
    p = subprocess.run([sys.executable, *args], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    out = p.stdout.decode("utf-8", errors="replace")
    print(out, flush=True)
    if p.returncode not in expect:
        print(f"!! FAIL: 終了コード {p.returncode}（期待値 {expect}）")
        sys.exit(1)
    return out


def main() -> None:
    # CI のコンソールは cp1252 などのことがあるので、日本語を出力できるよう UTF-8 にする
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, io.TextIOWrapper):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parent, child = (os.path.abspath(a) for a in sys.argv[1:3])
    ps, cs = os.path.join(parent, "scripts"), os.path.join(child, "scripts")
    work = os.path.join(tempfile.mkdtemp(), "my slides")  # 空白を含むパス
    os.makedirs(work)
    tex = os.path.join(work, "slides.tex")
    figs = os.path.join(work, "figures")

    run([os.path.join(ps, "init.py"), tex])
    for name in ("architecture", "dataflow"):
        run([os.path.join(cs, "init.py"), os.path.join(figs, f"{name}.typ")])
    # 雛形の図は全面図解の配置枠（135x47mm）に収まる（文字が小さすぎない）こと
    out = run([os.path.join(cs, "build.py"), "--target", "135x47", os.path.join(figs, "architecture.typ")])
    assert "配置枠 135mm × 47mm" in out
    # 左図・右解説の枠では小さすぎる警告（終了コード 2）が出ることも確かめる
    run([os.path.join(cs, "build.py"), "--target", "85x47", "--no-preview", os.path.join(figs, "dataflow.typ")],
        expect=(2,))
    out = run([os.path.join(ps, "build.py"), "--dpi", "60", tex])
    pngs = [f for f in os.listdir(work) if f.startswith("preview_page-") and f.endswith(".png")]
    print(f"プレビュー PNG: {len(pngs)} 枚")
    if len(pngs) != 7:
        print("!! FAIL: プレビュー PNG が 7 枚ではありません")
        sys.exit(1)
    run([os.path.join(ps, "build.py"), "--clean", tex])
    run([os.path.join(cs, "build.py"), "--clean", os.path.join(figs, "architecture.typ")])
    left = sorted(os.listdir(work))
    print(f"後片付け後: {left}")
    if left != ["figures", "pptslide.sty", "slides.pdf", "slides.tex"]:
        print("!! FAIL: 後片付け後のファイルが想定と異なります")
        sys.exit(1)
    shutil.rmtree(os.path.dirname(work))
    print("\n通しビルドの検証に成功しました")


if __name__ == "__main__":
    main()
