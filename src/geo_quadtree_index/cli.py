"""CLI for geo-quadtree-index."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import Quadtree


def build_parser():
    p = argparse.ArgumentParser(
        prog="geo-quadtree-index", description="Quadtree spatial index demo."
    )
    p.add_argument(
        "--points", type=Path, default=None, help="JSONL {id, x, y} points (demo points if omitted)"
    )
    p.add_argument("--query-kind", choices=["radius", "bbox", "nearest"], default="nearest")
    p.add_argument("--x", type=float, default=0.1)
    p.add_argument("--y", type=float, default=0.1)
    p.add_argument("--radius", type=float, default=1.0)
    p.add_argument("--bbox", default="-1,-1,1,1")
    p.add_argument("--k", type=int, default=3)
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        tree = Quadtree()
        if args.points:
            for line in args.points.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    row = json.loads(line)
                    tree.insert(row["id"], row["x"], row["y"])
        else:
            for i, (x, y) in enumerate([(0, 0), (0.2, 0.1), (5, 5), (-3, 2)]):
                tree.insert(f"p{i}", x, y)
        if args.query_kind == "radius":
            hits = tree.query_radius(args.x, args.y, args.radius)
        elif args.query_kind == "bbox":
            hits = tree.query_bbox([float(v) for v in args.bbox.split(",")])
        else:
            hits = tree.nearest(args.x, args.y, k=args.k)
        print(json.dumps(hits, indent=2) if args.json else hits)
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
