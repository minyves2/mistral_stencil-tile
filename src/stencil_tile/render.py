"""Serialize tile geometry to SVG with physical units, plus a 2x2 preview."""

from pathlib import Path

from shapely import affinity
from shapely.geometry import Polygon
from shapely.geometry.base import BaseGeometry


def _num(value: float) -> str:
    return f"{value:g}"


def _polygons(geom: BaseGeometry):
    if geom.is_empty:
        return
    if isinstance(geom, Polygon):
        yield geom
    elif hasattr(geom, "geoms"):
        for part in geom.geoms:
            yield from _polygons(part)


def _ring_path(coords) -> str:
    points = " L ".join(f"{x:.3f},{y:.3f}" for x, y in coords)
    return f"M {points} Z"


def _polygon_path(polygon: Polygon) -> str:
    parts = [_ring_path(polygon.exterior.coords)]
    parts.extend(_ring_path(ring.coords) for ring in polygon.interiors)
    return " ".join(parts)


def _geometry_paths(geom: BaseGeometry) -> list:
    return [
        _polygon_path(polygon)
        for polygon in _polygons(geom)
        if polygon.area > 1e-9
    ]


def _svg_document(width_mm: float, height_mm: float, paths: list, title: str) -> str:
    body = "\n".join(f'    <path d="{d}" />' for d in paths)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{_num(width_mm)}mm" height="{_num(height_mm)}mm" viewBox="0 0 {_num(width_mm)} {_num(height_mm)}">
  <title>{title}</title>
  <g fill="#000000" fill-rule="evenodd">
{body}
  </g>
</svg>
"""


def write_tile_svg(pieces: list, width_mm: float, height_mm: float, file) -> None:
    paths = []
    for piece in pieces:
        paths.extend(_geometry_paths(piece))
    Path(file).write_text(
        _svg_document(width_mm, height_mm, paths, "stencil tile"), encoding="utf-8"
    )


def write_preview_svg(pieces: list, width_mm: float, height_mm: float, file) -> None:
    paths = []
    for ox, oy in ((0, 0), (width_mm, 0), (0, height_mm), (width_mm, height_mm)):
        for piece in pieces:
            shifted = affinity.translate(piece, ox, oy) if (ox or oy) else piece
            paths.extend(_geometry_paths(shifted))
    Path(file).write_text(
        _svg_document(2 * width_mm, 2 * height_mm, paths, "2x2 tile preview"),
        encoding="utf-8",
    )
