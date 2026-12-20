from shapely.geometry import Point

from stencil_tile import constraints


def circle(x, y, r):
    return Point(x, y).buffer(r, quad_segs=64)


def test_overlap_detected():
    errors = constraints.validate([circle(0, 0, 10), circle(5, 0, 10)], 450, 450, 3)
    assert any("overlap" in e for e in errors)


def test_min_distance_detected():
    # Gap of 2 mm between the circles.
    errors = constraints.validate([circle(0, 0, 10), circle(22, 0, 10)], 450, 450, 3)
    assert any("closer than" in e for e in errors)


def test_valid_layout():
    assert constraints.validate([circle(0, 0, 10), circle(100, 0, 10)], 450, 450, 3) == []


def test_wraparound_overlap_detected():
    # Direct distance is 440 mm, but across the tile edge the circles overlap.
    errors = constraints.validate([circle(5, 225, 10), circle(445, 225, 10)], 450, 450, 3)
    assert any("overlap" in e for e in errors)


def test_wraparound_distance_ok():
    # Across the wrap the gap is 5 mm: valid.
    errors = constraints.validate([circle(5, 225, 10), circle(430, 225, 10)], 450, 450, 3)
    assert errors == []


def test_self_overlap_across_wrap_detected():
    # A shape wider than the tile overlaps its own wrapped copy.
    errors = constraints.validate([circle(225, 225, 300)], 450, 450, 3)
    assert any("overlap" in e for e in errors)
