import argparse
import glob
import os
import shutil
from PIL import Image, ImageOps


def is_white_background(im: Image.Image, threshold: int = 235, ratio_needed: float = 0.85) -> bool:
    w, h = im.size
    px = im.load()
    samples = []
    for x in range(0, w, max(1, w // 20)):
        samples.append(px[x, 0])
        samples.append(px[x, h - 1])
    for y in range(0, h, max(1, h // 20)):
        samples.append(px[0, y])
        samples.append(px[w - 1, y])
    white_count = sum(1 for r, g, b in samples if r > threshold and g > threshold and b > threshold)
    return (white_count / len(samples)) >= ratio_needed


def main() -> None:
    parser = argparse.ArgumentParser(description="Resize & compress images for WeChat custom stickers")
    parser.add_argument("input_dir", help="Folder containing source images (.jpg/.png/.webp)")
    parser.add_argument(
        "-o", "--output-dir",
        default="stickers_ready",
        help="Output folder for compressed images (default: stickers_ready)",
    )
    parser.add_argument(
        "--max-size",
        type=int,
        default=512,
        help="Max width/height in pixels (default: 512)",
    )
    parser.add_argument(
        "--quality",
        type=int,
        default=85,
        help="JPEG quality 1-95 (default: 85)",
    )
    parser.add_argument(
        "--split-white-bg",
        action="store_true",
        help="Split output into white_bg/ and other_bg/ subfolders",
    )
    args = parser.parse_args()

    exts = ("*.jpg", "*.jpeg", "*.png", "*.webp")
    files = []
    for ext in exts:
        files.extend(glob.glob(os.path.join(args.input_dir, ext)))
    files.sort()

    if not files:
        print(f"No supported images found in {args.input_dir}")
        return

    if args.split_white_bg:
        os.makedirs(os.path.join(args.output_dir, "white_bg"), exist_ok=True)
        os.makedirs(os.path.join(args.output_dir, "other_bg"), exist_ok=True)
    else:
        os.makedirs(args.output_dir, exist_ok=True)

    before_bytes = sum(os.path.getsize(f) for f in files)
    after_bytes = 0
    max_after = 0

    for f in files:
        base = os.path.splitext(os.path.basename(f))[0] + ".jpg"
        with Image.open(f) as im:
            im = ImageOps.exif_transpose(im).convert("RGB")
            im.thumbnail((args.max_size, args.max_size), Image.Resampling.LANCZOS)
            sub = ("white_bg" if is_white_background(im) else "other_bg") if args.split_white_bg else ""
            out_path = os.path.join(args.output_dir, sub, base) if sub else os.path.join(args.output_dir, base)
            im.save(out_path, "JPEG", quality=args.quality, optimize=True)

        sz = os.path.getsize(out_path)
        after_bytes += sz
        max_after = max(max_after, sz)

    print(f"Processed: {len(files)} images")
    print(f"Before: {before_bytes / (1024 * 1024):.2f} MB -> After: {after_bytes / (1024 * 1024):.2f} MB")
    print(f"Max single file: {max_after / 1024:.1f} KB")


if __name__ == "__main__":
    main()
