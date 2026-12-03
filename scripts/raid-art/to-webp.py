import sys
from pathlib import Path
from PIL import Image


def convert_one(src: Path, dst: Path, max_edge: int = 640, pad: int = 5) -> dict:
    im = Image.open(src).convert("RGBA")
    alpha = im.getchannel("A")
    # Verify actual transparency (corners should be transparent or alpha min == 0)
    a_min, a_max = alpha.getextrema()
    if a_min > 10:
        raise RuntimeError(f"{src} is NOT transparent (min alpha={a_min})")
    # Compute tight bbox ignoring faint alpha noise <= 8
    mask = alpha.point(lambda a: 255 if a > 8 else 0)
    bbox = mask.getbbox()
    if not bbox:
        raise RuntimeError(f"{src} appears completely empty/transparent")
    cropped = im.crop(bbox)
    w, h = cropped.size
    inner_max = max_edge - pad * 2
    scale = min(1.0, inner_max / max(w, h))
    nw, nh = max(1, round(w * scale)), max(1, round(h * scale))
    if scale < 1.0:
        cropped = cropped.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (nw + pad * 2, nh + pad * 2), (0, 0, 0, 0))
    canvas.paste(cropped, (pad, pad), cropped)
    dst.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(dst, format="WEBP", quality=88, method=6)
    return {"src": str(src), "dst": str(dst), "size": canvas.size, "bytes": dst.stat().st_size}


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python to-webp.py <src_dir> <dst_dir>", file=sys.stderr)
        sys.exit(2)
    src_dir = Path(sys.argv[1])
    dst_dir = Path(sys.argv[2])
    for d in ("easy", "normal", "hard"):
        src = src_dir / f"boss-{d}.png"
        if not src.exists():
            raise FileNotFoundError(f"Missing {src}")
        info = convert_one(src, dst_dir / f"boss-{d}.webp")
        print(f"OK {info['dst']} {info['size']} {info['bytes']}B")
