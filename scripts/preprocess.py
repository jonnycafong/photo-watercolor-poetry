#!/usr/bin/env python3
"""原片预处理：EXIF 方向归一化 + 压缩为图生图工作图。

手机竖拍照片常携带 EXIF orientation=6，不归一化会导致生成横图，必须先转正。

用法:
  python3 scripts/preprocess.py <原片> -o <工作图输出.jpg> [--max-width 1600]
"""
import argparse
import os

from PIL import Image, ImageOps


def main():
    ap = argparse.ArgumentParser(description="原片预处理：EXIF 转正 + 等比压缩")
    ap.add_argument("photo", help="原片路径")
    ap.add_argument("-o", "--output", required=True, help="工作图输出路径 (.jpg)")
    ap.add_argument("--max-width", type=int, default=1600, help="工作图最大宽度，默认 1600")
    args = ap.parse_args()

    im = Image.open(args.photo)
    fixed = ImageOps.exif_transpose(im)
    fixed.thumbnail((args.max_width, args.max_width * 3), Image.LANCZOS)
    fixed.convert("RGB").save(args.output, quality=92)
    print(f"工作图: {args.output} {fixed.size} (原图 {im.size}, EXIF方向 {im.getexif().get(274, 1)})")


if __name__ == "__main__":
    main()
