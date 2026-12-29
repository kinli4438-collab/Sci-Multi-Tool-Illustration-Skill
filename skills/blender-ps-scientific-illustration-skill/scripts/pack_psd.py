"""Wrap registered, same-depth PNG states in an editable multi-layer PSD.

The input order is bottom to top. Only --show is visible, so that several
full-scene renders never accidentally double their shadows. No resampling.
Optional dependencies: psd-tools[composite]>=1.29, pypng, numpy, Pillow.
"""
import argparse
from pathlib import Path
from io import BytesIO
import numpy as np
import png
from PIL import ImageCms
from psd_tools import PSDImage
from psd_tools.api.layers import PixelLayer
from psd_tools.psd.image_resources import ImageResource
from psd_tools.constants import Resource, Compression


def read_png(path):
    with path.open("rb") as handle:
        w, h, rows, info = png.Reader(file=handle).read()
        depth, n = info["bitdepth"], info["planes"]
        if depth not in (8,16) or n not in (1,3,4) or "palette" in info or "transparent" in info:
            raise ValueError(f"Use 8/16-bit RGB, RGBA or grayscale PNG without indexed colors: {path}")
        if max(w,h)>30000 or w*h>36000000:
            raise ValueError("Too large for this in-memory example. Use a native layered editor.")
        array = np.empty((h,w,n),np.uint16 if depth==16 else np.uint8)
        for y, row in enumerate(rows):
            array[y] = np.asarray(row).reshape(w,n)
    if n==1:
        array = np.repeat(array,3,axis=2)
    return array


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--out",required=True,type=Path)
    args.add_argument("--show",required=True,help="Exact stem of initially visible PNG")
    args.add_argument("--srgb",action="store_true",help="Tag known sRGB inputs without converting pixels")
    args.add_argument("images",nargs="+",type=Path)
    opt=args.parse_args()
    names=[p.stem for p in opt.images]
    if opt.out.suffix.lower()!=".psd" or opt.out.exists():
        raise ValueError("Specify a new PSD filename")
    if opt.show not in names or len(set(names))!=len(names) or any(len(x)>63 for x in names):
        raise ValueError("Choose a visible stem and use short unique layer names")
    if any(p.suffix.lower()!=".png" for p in opt.images):
        raise ValueError("Only .png inputs are accepted")
    doc=None
    for src in opt.images:
        arr=read_png(src)
        h,w=arr.shape[:2]
        depth=arr.dtype.itemsize*8
        if doc is None:
            doc=PSDImage.new("RGBA",(w,h),depth=depth)
            doc.background_color=None
            if opt.srgb:
                icc=ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
                doc.image_resources[Resource.ICC_PROFILE]=ImageResource(key=Resource.ICC_PROFILE,data=icc)
        if (w,h)!=doc.size or depth!=doc.depth:
            raise ValueError("Use the same size and bit depth for all inputs")
        layer=PixelLayer.fromarray(arr,doc,name=src.stem,compression=Compression.ZIP_WITH_PREDICTION)
        layer.visible=(src.stem==opt.show)
    record=BytesIO()
    doc.save(record)
    record.seek(0)
    test=PSDImage.open(record)
    if test.size!=doc.size or test.depth!=doc.depth or [l.name for l in test]!=names:
        raise RuntimeError("PSD header or layer names changed")
    if [l.name for l in test if l.visible]!=[opt.show]:
        raise RuntimeError("Unexpected visibility after round trip")
    for layer, path in zip(test,opt.images):
        arr=read_png(path)
        back=layer.toarray()
        if back is None or back.shape[:2]!=arr.shape[:2] or back.shape[2]<arr.shape[2]:
            raise RuntimeError(f"Channel mismatch: {layer.name}")
        recovered=np.rint(back[:,:,:arr.shape[2]]*np.iinfo(arr.dtype).max).astype(arr.dtype)
        if not np.array_equal(recovered,arr):
            raise RuntimeError(f"Pixel mismatch: {layer.name}")
    with opt.out.open("xb") as dest:
        dest.write(record.getbuffer())
    print("Verified", doc.size, doc.depth, "bits,",len(names),"layers,",opt.out)


if __name__=="__main__":
    main()
