import json

from geo_quadtree_index import Quadtree
from geo_quadtree_index.cli import main


def make_tree():
    tree = Quadtree(bounds=(-10, -10, 10, 10), capacity=2)
    for i in range(20):
        tree.insert(f"p{i}", float(i % 5 - 2), float(i // 5 - 2))
    return tree


def test_radius_and_bbox():
    tree = make_tree()
    hits = tree.query_radius(0, 0, 1.5)
    assert hits and all(h["distance"] <= 1.5 for h in hits)
    assert hits == sorted(hits, key=lambda h: h["distance"])
    box = tree.query_bbox((-1, -1, 0, 0))
    assert all(-1 <= h["x"] <= 0 and -1 <= h["y"] <= 0 for h in box)


def test_nearest_delete_update():
    tree = make_tree()
    nearest = tree.nearest(0.1, 0.1, k=1)
    assert nearest[0]["distance"] < 0.3
    assert tree.delete("p0") is True
    assert tree.count() == 19
    tree.insert("p0", 9, 9)
    assert tree.nearest(9, 9, k=1)[0]["id"] == "p0"


def test_cli(capsys):
    assert main(["--x", "0.1", "--y", "0.1", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload
