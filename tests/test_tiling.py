import pytest
from shapely.geometry import Point

from stencil_tile import tiling


def test_wrap_preserves_area():
    geom = Point(10, 225).buffer(15, quad_segs=64)
    pieces = tiling.tile_content([geom], 450, 450)
    total = sum(p.area for p in pieces)
    assert total == pytest.approx(geom.area, rel=1e-6)


def test_edge_crossing_produces_pieces_on_both_sides():
    geom = Point(10, 225).buffer(15, quad_segs=64)
    pieces = tiling.tile_content([geom], 450, 450)
    minx = min(p.bounds[0] for p in pieces)
    maxx = max(p.bounds[2] for p in pieces)
    assert minx == pytest.approx(0)
    assert maxx == pytest.approx(450)


def test_inside_shape_stays_single_piece():
    geom = Point(225, 225).buffer(30, quad_segs=64)
    pieces = tiling.tile_content([geom], 450, 450)
    assert len(pieces) == 1
    assert pieces[0].area == pytest.approx(geom.area, rel=1e-6)
