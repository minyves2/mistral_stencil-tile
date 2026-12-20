"""Wrap-around (toroidal) tiling: replicate over neighbor tiles, clip to the base tile."""

from shapely import affinity
from shapely.geometry import box
from shapely.geometry.base import BaseGeometry

NEIGHBORHOOD = (-1, 0, 1)


def wrap_offsets(width_mm: float, height_mm: float) -> list:
    """The 3x3 neighborhood of tile offsets, including (0, 0)."""
    return [
        (dx * width_mm, dy * height_mm)
        for dx in NEIGHBORHOOD
        for dy in NEIGHBORHOOD
    ]


def tile_content(
    instances: list, width_mm: float, height_mm: float
) -> list:
    """Clip all wrap-around copies to the base tile; edge crossings reappear opposite."""
    base = box(0, 0, width_mm, height_mm)
    pieces = []
    for geom in instances:
        for dx, dy in wrap_offsets(width_mm, height_mm):
            shifted = affinity.translate(geom, dx, dy) if (dx or dy) else geom
            if not shifted.intersects(base):
                continue
            clipped = shifted.intersection(base)
            if not clipped.is_empty and clipped.area > 1e-9:
                pieces.append(clipped)
    return pieces
