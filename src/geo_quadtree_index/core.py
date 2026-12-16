"""2D point Quadtree with radius, bbox, and k-NN queries."""

from __future__ import annotations

import math


class _Node:
    __slots__ = ("bounds", "points", "children")

    def __init__(self, bounds):
        self.bounds = bounds  # (min_x, min_y, max_x, max_y)
        self.points = []
        self.children = None


class Quadtree:
    def __init__(self, bounds=(-180.0, -90.0, 180.0, 90.0), capacity=4):
        if capacity < 1:
            raise ValueError("capacity must be positive")
        self.root = _Node(tuple(float(v) for v in bounds))
        self.capacity = int(capacity)
        self._index = {}

    def _quadrant(self, node, x, y):
        min_x, min_y, max_x, max_y = node.bounds
        mid_x, mid_y = (min_x + max_x) / 2, (min_y + max_y) / 2
        east = x >= mid_x
        north = y >= mid_y
        idx = (0 if not east else 1) + (0 if not north else 2)
        bounds = [
            (min_x, min_y, mid_x, mid_y),
            (mid_x, min_y, max_x, mid_y),
            (min_x, mid_y, mid_x, max_y),
            (mid_x, mid_y, max_x, max_y),
        ][idx]
        return idx, bounds

    def insert(self, point_id, x, y):
        x, y = float(x), float(y)
        if point_id in self._index:
            self.delete(point_id)
        self._index[point_id] = (x, y)
        self._insert(self.root, point_id, x, y)

    def _insert(self, node, point_id, x, y):
        if node.children is None:
            node.points.append((point_id, x, y))
            if len(node.points) <= self.capacity:
                return
            points, node.points = node.points, []
            node.children = [None] * 4
            for pid, px, py in points:
                self._insert_into_child(node, pid, px, py)
            return
        self._insert_into_child(node, point_id, x, y)

    def _insert_into_child(self, node, point_id, x, y):
        idx, bounds = self._quadrant(node, x, y)
        if node.children[idx] is None:
            node.children[idx] = _Node(bounds)
        self._insert(node.children[idx], point_id, x, y)

    def delete(self, point_id):
        if point_id not in self._index:
            return False
        del self._index[point_id]

        def remove(node):
            node.points = [p for p in node.points if p[0] != point_id]
            for child in node.children or []:
                if child:
                    remove(child)

        remove(self.root)
        return True

    def _walk(self, node):
        if node is None:
            return
        yield from node.points
        if node.children:
            for child in node.children:
                yield from self._walk(child)

    def query_radius(self, x, y, radius):
        hits = []
        for pid, px, py in self._walk(self.root):
            dist = math.sqrt((px - x) ** 2 + (py - y) ** 2)
            if dist <= radius:
                hits.append({"id": pid, "x": px, "y": py, "distance": dist})
        return sorted(hits, key=lambda h: h["distance"])

    def query_bbox(self, bbox):
        min_x, min_y, max_x, max_y = (float(v) for v in bbox)
        return [
            {"id": pid, "x": px, "y": py}
            for pid, px, py in self._walk(self.root)
            if min_x <= px <= max_x and min_y <= py <= max_y
        ]

    def nearest(self, x, y, k=1):
        return self.query_radius(x, y, math.inf)[: int(k)]

    def count(self):
        return len(self._index)
