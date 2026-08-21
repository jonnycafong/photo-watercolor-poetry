#!/usr/bin/env python3
"""题诗合成器：把全出血水彩中间稿装裱为外部留白版式并题诗（流水线确定性核心）。

版式为「外部留白」：中间稿要求画面内容画到四边（全出血），四周留白与诗句
全部由本脚本在纯白画布上排版——非确定性的交给图像生成，确定性的交给代码。

用法:
  python3 scripts/compose.py <中间稿> <诗句> -o <输出.png> [--preset standard-70]
  # 重裱旧版内嵌留白中间稿（画面自带白边）：
  python3 scripts/compose.py <中间稿> "执子之手，与子偕老" -o out.png \
      --crop 19,20,1600,1835

版式预设（边距为画布占比，自上而下递进留白）:
  classic-50    顶12.5% / 左右25%  / 底37.5%  大留白画廊式
  standard-70   顶12.5% / 左右15%  / 底17.5%  标准装裱式（推荐）
  frame-75      顶11.1% / 左右12.5% / 底22.3%  四边均衡+底部题诗条
"""
import argparse
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_FONT = os.path.join(REPO, "assets", "fonts", "Muyao-Softbrush.ttf")

INK = (43, 42, 40)
POEM_W_CONTENT = 0.95   # 诗句墨宽占内容宽
LETTER_SPACING = 0.35   # 字距（em）
PUNCT_SPACING = 0.08    # 标点邻接处的字距
PUNCT_ADVANCE = 0.5     # 标点字格宽（半宽）
PUNCT = set("，。、！？；：")

PRESETS = {
    "classic-50":  dict(top=0.125, side=0.25,   bottom=0.375,  poem_y=0.92),
    "standard-70": dict(top=0.125, side=0.15,   bottom=0.175,  poem_y=0.92),
    "frame-75":    dict(top=0.1112, side=0.125,  bottom=0.2225, poem_y=0.889),
}


def whitepoint(img):
    """白点归一化：旧版中间稿常带纸色底(RGB≈249)，直接贴纯白画布会露出
    矩形接缝；把高光区平滑映射到纯白，墨色区不受影响。"""
    lut = list(range(238)) + [round(238 + (v - 238) * 1.7) for v in range(238, 248)] + [255] * 8
    return Image.merge("RGB", [b.point(lut) for b in img.split()])


def compose(art_path, poem, out_path, preset_name, font_path, crop=None, poem_y=None):
    p = PRESETS[preset_name]
    art = Image.open(art_path).convert("RGB")
    if crop:
        art = whitepoint(art.crop(crop))
    w, h = art.size

    # 画布由边距占比反推：宽 = w/(1-2*side)，高 = h/(1-top-bottom)
    canvas_w = round(w / (1 - 2 * p["side"]))
    canvas_h = round(h / (1 - p["top"] - p["bottom"]))
    side = round(p["side"] * canvas_w)
    top = round(p["top"] * canvas_h)
    bottom = canvas_h - top - h
    canvas = Image.new("RGB", (canvas_w, canvas_h), (255, 255, 255))
    canvas.paste(art, (side, top))

    layer = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)

    # 字号：总字格宽度 = 目标墨宽
    em_sum = sum(PUNCT_ADVANCE if ch in PUNCT else 1.0 for ch in poem)
    spacing_em = sum(PUNCT_SPACING if (poem[i] in PUNCT or poem[i - 1] in PUNCT) else LETTER_SPACING
                     for i in range(1, len(poem)))
    size = round(POEM_W_CONTENT * w / (em_sum + spacing_em))
    # 横幅/方幅时画布矮而内容宽，按内容宽度定字号会导致诗句过大；用画布高度 7% 封顶
    size = min(size, round(0.07 * canvas_h))
    font = ImageFont.truetype(font_path, size)
    ascent, descent = font.getmetrics()

    # 字格网格定位 + 收集实际墨迹范围
    positions, xx = [], 0.0
    ink_l, ink_r = None, None
    for i, ch in enumerate(poem):
        if i > 0:
            sp = PUNCT_SPACING if (ch in PUNCT or poem[i - 1] in PUNCT) else LETTER_SPACING
            xx += sp * size
        positions.append(xx)
        bbox = draw.textbbox((xx, 0), ch, font=font)
        ink_l = bbox[0] if ink_l is None else min(ink_l, bbox[0])
        ink_r = bbox[2] if ink_r is None else max(ink_r, bbox[2])
        xx += (PUNCT_ADVANCE if ch in PUNCT else 1.0) * size

    # 光学居中：按墨迹整体范围平移（字面等距会因字形左右留白不一而视觉偏斜）
    # 共享基线：所有字同一 y_top
    offset = (canvas_w - (ink_r - ink_l)) / 2 - ink_l
    y_top = (poem_y or p["poem_y"]) * canvas_h - (ascent + descent) / 2
    for ch, px in zip(poem, positions):
        draw.text((px + offset, y_top), ch, font=font, fill=INK + (255,))

    layer = layer.filter(ImageFilter.GaussianBlur(0.5))
    final = Image.alpha_composite(canvas.convert("RGBA"), layer).convert("RGB")
    final.save(out_path)
    print(f"{out_path}: 画布{canvas_w}x{canvas_h} 内容{w}x{h}@({side},{top}) "
          f"边距 上{top} 下{bottom} 左右{side} 字号{size}px 墨宽{ink_r - ink_l:.0f}px")


def main():
    ap = argparse.ArgumentParser(description="水彩中间稿装裱题诗合成器")
    ap.add_argument("art", help="水彩中间稿路径（全出血）")
    ap.add_argument("poem", help="诗句，如 \"偷得浮生半日闲\"")
    ap.add_argument("-o", "--output", required=True, help="成品输出路径 (.png)")
    ap.add_argument("--preset", choices=PRESETS, default="standard-70", help="版式预设")
    ap.add_argument("--font", default=DEFAULT_FONT, help="题诗字体 .ttf 路径")
    ap.add_argument("--crop", help="重裱模式：裁切框 l,t,r,b（源图像素），用于画面自带白边的旧版中间稿")
    ap.add_argument("--poem-y", type=float, help="诗句中心纵位置（画布高占比），默认取预设值")
    args = ap.parse_args()

    crop = tuple(int(v) for v in args.crop.split(",")) if args.crop else None
    compose(args.art, args.poem, args.output, args.preset, args.font, crop, args.poem_y)


if __name__ == "__main__":
    main()
