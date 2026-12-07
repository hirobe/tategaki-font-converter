#!/usr/bin/env python3
"""フォントから焼き込み縦書き派生ファイルを事前生成する。

使い方::

    tategaki-font-converter path/to/font.otf

同じディレクトリに ``<stem>.vertbake.otf`` を書く。
変換本体は ``tategaki_font_converter.worker.build_vert_derived`` を使う（決定的）。

元は comicllm の ``editor/make_vert_font.py`` / ``editor/vert_font_worker.py``
（issue #2193 / #2338）。単独のコマンドとして使えるように切り出した。
"""
from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

from tategaki_font_converter.worker import build_vert_derived


def output_path(src: Path) -> Path:
    """``<stem>.vertbake.otf``。"""
    return src.with_name(f"{src.stem}.vertbake.otf")


def convert_font(src: Path) -> Path:
    """焼き込み派生フォントを書き、パスを返す。

    同じ入力からは同じバイト列になる（決定的）。
    """
    src = Path(src)
    if not src.is_file():
        raise FileNotFoundError(f"フォントがありません: {src}")
    out_font = output_path(src)
    with tempfile.TemporaryDirectory(prefix="make_vert_", dir=str(src.parent)) as tmp:
        tmp_font = Path(tmp) / out_font.name
        build_vert_derived(src, tmp_font)
        tmp_font.replace(out_font)
    return out_font


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="tategaki-font-converter",
        description="焼き込み縦書き派生フォント (<stem>.vertbake.otf) を生成する",
    )
    parser.add_argument("font", type=Path, help="元フォントのパス")
    args = parser.parse_args(argv)
    try:
        out_font = convert_font(args.font)
    except Exception as exc:  # noqa: BLE001
        print(f"error: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    print(f"wrote {out_font}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
