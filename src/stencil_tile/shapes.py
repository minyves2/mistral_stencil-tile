"""Parse static SVG files into shapely polygon geometry.

Coordinates are interpreted as millimeters. svgelements has already baked
group, element and viewBox transforms into the coordinates; any transform
left on an element itself is applied manually when sampling points.
"""

import math
from functools import reduce
from pathlib import Path

from shapely.geometry import Polygon as ShapelyPolygon
from shapely.geometry.base import BaseGeometry
from shapely.ops import unary_union
from svgelements import (
    SVG,
    Circle,
    Close,
    Ellipse,
    Line,
    Move,
    Polygon,
    Rect,
    Shape,
)
from svgelements import Path as SvgPath

CURVE_SAMPLES = 32
ELLIPSE_SAMPLES = 64
IDENTITY = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)


class SvgShapeError(ValueError):
    pass


def _apply_matrix(point, matrix):
    if matrix is None:
        return point
    values = (matrix.a, matrix.b, matrix.c, matrix.d, matrix.e, matrix.f)
    if values == IDENTITY:
        return point
    a, b, c, d, e, f = values
    x, y = point.real, point.imag
    return complex(a * x + c * y + e, b * x + d * y + f)


def _path_rings(path, matrix):
    rings = []
    current = None
    for segment in path:
        if isinstance(segment, Move):
            if current:
                rings.append(current)
            current = [_apply_matrix(segment.end, matrix)]
        elif isinstance(segment, Close):
            if current:
                rings.append(current)
                current = None
        else:
            if current is None:
                current = []
            steps = 1 if isinstance(segment, Line) else CURVE_SAMPLES
            for i in range(1, steps + 1):
                current.append(_apply_matrix(segment.point(i / steps), matrix))
    if current:
        rings.append(current)
    return rings


def _ellipse_ring(element, matrix):
    ring = []
    for i in range(ELLIPSE_SAMPLES):
        t = 2 * math.pi * i / ELLIPSE_SAMPLES
        point = complex(
            element.cx + element.rx * math.cos(t),
            element.cy + element.ry * math.sin(t),
        )
        ring.append(_apply_matrix(point, matrix))
    return ring


def _primitive_rings(element, matrix):
    if isinstance(element, SvgPath):
        return _path_rings(element, matrix)
    if isinstance(element, Rect):
        x, y, w, h = element.x, element.y, element.width, element.height
        corners = [
            complex(x, y),
            complex(x + w, y),
            complex(x + w, y + h),
            complex(x, y + h),
        ]
        return [[_apply_matrix(p, matrix) for p in corners]]
    if isinstance(element, (Circle, Ellipse)):
        return [_ellipse_ring(element, matrix)]
    if isinstance(element, Polygon):
        return [[_apply_matrix(p, matrix) for p in element.points]]
    raise SvgShapeError(
        f"unsupported SVG element <{type(element).__name__}> in shape file; "
        "only closed shapes (path, rect, circle, ellipse, polygon) are supported"
    )


def _rings_to_geometry(rings):
    polygons = []
    for ring in rings:
        coords = [(p.real, p.imag) for p in ring]
        if len(coords) < 3:
            continue
        polygon = ShapelyPolygon(coords)
        if not polygon.is_valid:
            polygon = polygon.buffer(0)
        if polygon.is_empty or polygon.area <= 0:
            continue
        polygons.append(polygon)
    if not polygons:
        return None
    # Even-odd combination: nested rings become holes.
    return reduce(lambda a, b: a.symmetric_difference(b), polygons)


def load_shape(file) -> BaseGeometry:
    file = Path(file)
    if not file.exists():
        raise SvgShapeError(f"shape file not found: {file}")
    try:
        svg = SVG.parse(str(file))
    except Exception as exc:
        raise SvgShapeError(f"could not parse {file}: {exc}") from exc

    geometries = []
    for element in svg.elements():
        if not isinstance(element, Shape):
            continue
        geometry = _rings_to_geometry(
            _primitive_rings(element, getattr(element, "transform", None))
        )
        if geometry is not None and not geometry.is_empty:
            geometries.append(geometry)
    if not geometries:
        raise SvgShapeError(f"no closed shapes found in {file}")
    result = unary_union(geometries)
    if result.is_empty or result.area <= 0:
        raise SvgShapeError(f"shapes in {file} have no area")
    return result
