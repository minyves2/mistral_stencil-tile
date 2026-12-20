import math
from pathlib import Path

import pytest

from stencil_tile.shapes import SvgShapeError, load_shape

EXAMPLES = Path(__file__).parent.parent / "examples"


def test_circle_area():
    geom = load_shape(EXAMPLES / "circle.svg")
    assert geom.area == pytest.approx(math.pi * 30**2, rel=0.01)


def test_star_loads():
    geom = load_shape(EXAMPLES / "star.svg")
    assert geom.area > 0
    assert geom.geom_type in ("Polygon", "MultiPolygon")


def test_hole_via_evenodd(tmp_path):
    svg = tmp_path / "donut.svg"
    svg.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" '
        'viewBox="0 0 100 100">'
        '<path d="M20,20 L80,20 L80,80 L20,80 Z M40,40 L40,60 L60,60 L60,40 Z"/>'
        "</svg>"
    )
    geom = load_shape(svg)
    assert geom.area == pytest.approx(3600 - 400, rel=1e-6)


def test_group_transform_applied(tmp_path):
    svg = tmp_path / "group.svg"
    svg.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="200" height="100" '
        'viewBox="0 0 200 100">'
        '<g transform="translate(100,0)"><rect x="10" y="20" width="30" height="40"/></g>'
        "</svg>"
    )
    geom = load_shape(svg)
    assert geom.bounds == pytest.approx((110, 20, 140, 60))


def test_line_rejected(tmp_path):
    svg = tmp_path / "line.svg"
    svg.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg">'
        '<line x1="0" y1="0" x2="10" y2="10"/>'
        "</svg>"
    )
    with pytest.raises(SvgShapeError):
        load_shape(svg)


def test_missing_file():
    with pytest.raises(SvgShapeError):
        load_shape("does-not-exist.svg")
