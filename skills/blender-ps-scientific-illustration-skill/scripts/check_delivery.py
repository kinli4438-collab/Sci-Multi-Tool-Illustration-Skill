"""只读核查 PSD 与 PNG 的尺寸、可编辑文字和保存时的合成预览。

用法和示例见 references/06-blender-photoshop.md。不会启动 Photoshop 或改写输入。
"""
import argparse
import math
import re
import sys
from collections import Counter
from pathlib import Path


def size_pair(value):
    match = re.fullmatch(r"([1-9]\d*)[xX×]([1-9]\d*)", value)
    if not match:
        raise argparse.ArgumentTypeError("请使用 WIDTHxHEIGHT，例如 3600x3600")
    return tuple(map(int, match.groups()))


def positive_ppi(value):
    number = float(value)
    if not math.isfinite(number) or number <= 0:
        raise argparse.ArgumentTypeError("ppi 应为大于零的有限数值")
    return number


def parameters():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("psd", type=Path, help="分层 PSD")
    parser.add_argument("png", type=Path, help="同一版的 PNG")
    parser.add_argument("--size", type=size_pair, help="要求的宽x高，单位为像素")
    parser.add_argument("--ppi", type=positive_ppi, help="同时核对两份文件的水平和垂直分辨率")
    parser.add_argument("--types", type=int, help="原生文字层数，递归统计")
    parser.add_argument("--pixels", type=int, help="普通像素层数，递归统计")
    parser.add_argument("--groups", type=int, help="分组数，含嵌套组")
    parser.add_argument("--label", action="append", default=[],
                        help="一整层的原生文字内容，可重复，用于核对重复标签的最少数量")
    parser.add_argument("--exact", action="store_true",
                        help="核对 8 位 RGB/RGBA 保存预览与 PNG 解码后的像素值，不做色彩空间转换")
    args = parser.parse_args()
    if any(v is not None and v < 0 for v in (args.types, args.pixels, args.groups)):
        parser.error("图层及组数不能为负")
    return args


def inspect(args):
    from PIL import Image, ImageChops
    from psd_tools import PSDImage
    from psd_tools.constants import ColorMode, Resource

    errors = []
    doc = PSDImage.open(args.psd)
    layers = list(doc.descendants())
    counts = Counter(layer.kind for layer in layers)
    strings = Counter(layer.text for layer in layers if layer.kind == "type")
    print(f"PSD {doc.width} × {doc.height} px，图层分类 {dict(counts)}")
    for kind, target in (("type", args.types), ("pixel", args.pixels), ("group", args.groups)):
        if target is not None and counts[kind] != target:
            errors.append(f"{kind} 数量为 {counts[kind]}，要求 {target}")
    for label, minimum in Counter(args.label).items():
        if strings[label] < minimum:
            errors.append(f"原生文字 {label!r} 有 {strings[label]} 层，要求至少 {minimum} 层")

    info = doc.image_resources.get_data(Resource.RESOLUTION_INFO)
    # Photoshop stores the resolution as 16.16 fixed point in pixels per inch.
    resolution = None if info is None else (info.horizontal / 65536, info.vertical / 65536)
    with args.png.open("rb") as stream:
        header = stream.read(26)
    if not header.startswith(b"\x89PNG\r\n\x1a\n") or len(header) != 26 or header[12:16] != b"IHDR":
        raise ValueError("第二个文件需要是有效的 PNG")
    with Image.open(args.png, formats=["PNG"]) as output:
        output.load()
        if getattr(output, "n_frames", 1) != 1:
            raise ValueError("只支持静态 PNG")
        png_ppi = output.info.get("dpi")
        print(f"PNG {output.width} × {output.height} px，PPI（PSD / PNG）{resolution} / {png_ppi}")
        if output.size != doc.size:
            errors.append("PSD 和 PNG 尺寸不一致")
        if args.size and doc.size != args.size:
            errors.append(f"PSD 尺寸不符合指定的 {args.size}")
        if args.ppi is not None:
            for name, pair in (("PSD", resolution), ("PNG", png_ppi)):
                if not pair or any(not math.isclose(v, args.ppi, abs_tol=0.05) for v in pair):
                    errors.append(f"{name} 分辨率缺失或与 {args.ppi} ppi 不符")
        if args.exact:
            if (doc.depth != 8 or doc.color_mode != ColorMode.RGB or
                    header[24] != 8 or output.mode not in ("RGB", "RGBA")):
                errors.append("严格比对只支持 8 位 RGB/RGBA。请核对位深和颜色模式")
            elif not doc.has_preview():
                errors.append("PSD 没有保存合成预览，无法进行严格比对")
            elif output.size == doc.size:
                flat = doc.topil(apply_icc=False)
                if flat is None or flat.mode not in ("RGB", "RGBA"):
                    errors.append("无法读取 RGB/RGBA 合成预览")
                else:
                    dif = ImageChops.difference(flat.convert("RGBA"), output.convert("RGBA"))
                    different = [band for band, limits in zip("RGBA", dif.getextrema()) if limits[1]]
                    if different:
                        errors.append("保存预览和 PNG 存在像素差异，涉及通道 " + "".join(different))
                    else:
                        print("PSD 保存预览和 PNG 的 RGBA 像素值一致，未验证 ICC 或重新渲染图层")
    for error in errors:
        print("未通过 · " + error, file=sys.stderr)
    if errors:
        return 1
    print("通过所选文件检查。仍需目视复核构图、字体与科学依据。")
    return 0


if __name__ == "__main__":
    options = parameters()
    try:
        status = inspect(options)
    except ImportError as exc:
        print(f"需要可用的 Pillow 和 psd-tools 环境。{exc}", file=sys.stderr)
        status = 2
    except Exception as exc:
        print(f"未能完整读取交付文件。{type(exc).__name__} {exc}", file=sys.stderr)
        status = 2
    sys.exit(status)
