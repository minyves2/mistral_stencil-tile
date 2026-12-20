"""Placement transforms: center on centroid, scale, mirror, rotate, translate, repeat."""

from shapely import affinity
from shapely.geometry.base import BaseGeometry


def place(
    shape: BaseGeometry,
    x_mm: float,
    y_mm: float,
    scale: float = 1.0,
    mirror: bool = False,
    rotate_deg: float = 0.0,
) -> BaseGeometry:
    """Center shape on its centroid, transform about the centroid, move centroid to (x, y)."""
    if scale <= 0:
        raise ValueError("scale must be greater than 0")
    centroid = shape.centroid
    geom = affinity.translate(shape, -centroid.x, -centroid.y)
    geom = affinity.scale(geom, scale, scale, origin=(0, 0))
    if mirror:
        geom = affinity.scale(geom, -1, 1, origin=(0, 0))
    if rotate_deg:
        geom = affinity.rotate(geom, rotate_deg, origin=(0, 0))
    return affinity.translate(geom, x_mm, y_mm)


def repeat(
    geom: BaseGeometry,
    count_x: int = 1,
    count_y: int = 1,
    dx_mm: float = 0.0,
    dy_mm: float = 0.0,
) -> list:
    """Grid of copies: count_x * count_y instances spaced by (dx_mm, dy_mm)."""
    if count_x < 1 or count_y < 1:
        raise ValueError("repeat counts must be >= 1")
    return [
        affinity.translate(geom, ix * dx_mm, iy * dy_mm)
        for ix in range(count_x)
        for iy in range(count_y)
    ]
