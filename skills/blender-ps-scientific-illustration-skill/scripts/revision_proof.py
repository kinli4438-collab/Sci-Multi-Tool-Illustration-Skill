"""Compare two full-size PNGs in one pass. Read-only inputs. Requires Pillow."""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageChops


def box(value):
    try:
        x, y, w, h = [int(k) for k in value.split(",")]
    except ValueError:
        raise argparse.ArgumentTypeError("区域格式为 x,y,宽,高")
    if min(x, y) < 0 or min(w, h) < 1:
        raise argparse.ArgumentTypeError("坐标不能为负，宽高须为正")
    return x, y, x+w, y+h


def count(mask):
    return mask.width*mask.height - mask.histogram()[0]


def panel(im, width, height):
    """Fit without upscaling. Composite a preview only. Never touch source pixels."""
    tile = im.copy()
    tile.thumbnail((width, height), Image.Resampling.LANCZOS)
    bg = Image.new("RGB", (width, height), "white")
    bg.paste(tile, ((width-tile.width)//2, (height-tile.height)//2), tile.getchannel("A"))
    return bg


def inspect(args):
    with Image.open(args.before) as a, Image.open(args.after) as b:
        if a.format != "PNG" or b.format != "PNG" or a.is_animated or b.is_animated:
            raise ValueError("只比较静态 PNG")
        if a.size != b.size:
            raise ValueError(f"画幅不一致 {a.size} / {b.size}，请按同机位、同尺寸导出，禁止缩放后判定")
        if any(i.mode not in ("RGB", "RGBA", "L", "LA", "P") for i in (a, b)):
            raise ValueError("请另外导出 8 位 PNG 供预览检查")
        width, height = a.size
        if any(r > width or d > height for _, _, r, d in args.region):
            raise ValueError("检查区域超出画面")
        # Pillow may otherwise silently reduce a 16-bit RGB PNG to 8-bit channels.
        for path in (args.before, args.after):
            with path.open("rb") as f:
                if f.read(25)[24] != 8:
                    raise ValueError("请另外导出 8 位 PNG 供预览检查")
        metadata = [key for key in ("icc_profile", "gamma", "srgb", "chromaticity")
                    if a.info.get(key) != b.info.get(key)]
        old, new = a.convert("RGBA"), b.convert("RGBA")
    diff = ImageChops.difference(old, new)
    mask = diff.getchannel(0)
    for i in range(1, 4):
        mask = ImageChops.lighter(mask, diff.getchannel(i))
    del diff
    changed = count(mask)
    bounds = mask.getbbox()
    by_region = [count(mask.crop(r)) for r in args.region]
    for r in args.region:
        mask.paste(0, r)
    outside = count(mask)
    if args.preview:
        # Fixed cell size prevents huge context even for print-resolution documents.
        rows = args.region or ([bounds] if bounds else [])
        cell, gap = 540, 12
        sheet = Image.new("RGB", (2*cell+gap, 430+len(rows)*336), "#ebeff3")
        sheet.paste(panel(new, sheet.width, 430), (0, 0))
        for i, r in enumerate(rows):
            for j, im in enumerate((old, new)):
                sheet.paste(panel(im.crop(r), cell, 324), (j*(cell+gap), 442+i*336))
        with args.preview.open("xb") as f:
            sheet.save(f, "PNG")
    issues = []
    if outside:
        issues.append("outside" if args.region else "not_identical")
    if metadata:
        issues.append("color_metadata")
    if args.region and not changed:
        issues.append("no_change")
    print(json.dumps(dict(size=[width, height], changed=changed, bounds=bounds,
                          per_region=by_region, outside=outside,
                          outside_bounds=mask.getbbox(), metadata=metadata,
                          review=issues), separators=(",", ":")))
    return int(bool(issues))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("before", type=Path)
    p.add_argument("after", type=Path)
    p.add_argument("--region", action="append", default=[], type=box,
                   help="允许变更范围 x,y,宽,高。多处可重复指定。省略时要求像素一致。")
    p.add_argument("--preview", type=Path,
                   help="新 PNG，上方整图，下方每行左旧右新。已有文件不会覆盖。")
    args = p.parse_args()
    if args.preview and args.preview.suffix.lower() != ".png":
        p.error("预览请使用新的 .png 路径")
    try:
        return inspect(args)
    except (OSError, ValueError, Image.DecompressionBombError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
