"""Render a PDF figure clip directly at the selected DPI."""
import argparse
import json
import math
from pathlib import Path

import pymupdf


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--page", type=int, required=True, help="PDF page number, starting at 1")
    parser.add_argument("--clip", type=float, nargs=4, required=True)
    parser.add_argument("--dpi", type=int, default=450)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.dpi <= 0 or not all(math.isfinite(value) for value in args.clip):
        parser.error("DPI must be positive and clip coordinates must be finite")

    with pymupdf.open(args.pdf) as document:
        if not 1 <= args.page <= len(document):
            parser.error(f"--page must be between 1 and {len(document)}")
        page = document[args.page - 1]
        clip = pymupdf.Rect(args.clip)
        if clip.is_empty or not page.rect.contains(clip):
            parser.error("clip must lie within the selected PDF page")
        pixmap = page.get_pixmap(clip=clip, dpi=args.dpi, alpha=False)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        pixmap.save(args.out)
        print(json.dumps({
            "page": args.page, "dpi": args.dpi, "width": pixmap.width, "height": pixmap.height,
            "drawings_in_page": len(page.get_drawings()),
            "note": "Rendering raster sources cannot restore missing detail.",
        }))


if __name__ == "__main__":
    main()
