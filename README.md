# geo-quadtree-index

2D Quadtree spatial index supporting radius queries, bounding-box scans, k-NN, inserts, deletes, and updates. Built with Python for geospatial geometry, spatial indexing, and routing, it is designed to run locally and be exercised entirely offline in tests.

## Problem

Radius and viewport queries over scattered points need spatial partitioning, not full scans. This quadtree splits quadrants at capacity with exact query semantics.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Nearest neighbors demo:

```bash
geo-quadtree-index --x 0.1 --y 0.1 --k 3 --json
```

3. Radius query:

```bash
geo-quadtree-index --query-kind radius --radius 2 --json
```

## Architecture

Nodes split into four quadrants past capacity, redistributing points. Queries walk the tree pruning by bounds (radius/kNN) or exact containment (bbox). The id index keeps updates O(log n)-ish via delete+insert.

## Usage

```python
from geo_quadtree_index import Quadtree

tree = Quadtree()
tree.insert("a", 0.0, 0.0)
print(tree.nearest(0.1, 0.1, k=1))
```

CLI flags: `--points PATH`, `--query-kind {radius,bbox,nearest}`, `--x`, `--y`, `--radius`, `--bbox`, `--k`, and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
