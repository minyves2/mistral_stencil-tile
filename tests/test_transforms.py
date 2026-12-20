import pytest
from shapely import affinity
from shapely.geometry import box

from stencil_tile import transforms


def test_place_moves_centroid_to_target():
    geom = transforms.place(box(0, 0, 10, 10), 100, 200)
    assert geom.centroid.x == pytest.approx(100)
    assert geom.centroid.y == pytest.approx(200)


def test_place_scale():
    geom = transforms.place(box(0, 0, 10, 10), 0, 0, scale=2)
    minx, miny, maxx, maxy = geom.bounds
    assert maxx - minx == pytest.approx(20)
    assert maxy - miny == pytest.approx(20)


def test_place_rejects_nonpositive_scale():
    with pytest.raises(ValueError):
        transforms.place(box(0, 0, 10, 10), 0, 0, scale=0)


def test_mirror_is_flip_about_centroid():
    shape = box(0, 0, 10, 20)
    plain = transforms.place(shape, 50, 50)
    mirrored = transforms.place(shape, 50, 50, mirror=True)
    expected = affinity.scale(plain, -1, 1, origin=(50, 50))
    assert mirrored.symmetric_difference(expected).area == pytest.approx(0, abs=1e-6)


def test_rotate_swaps_bounds():
    geom = transforms.place(box(0, 0, 10, 20), 0, 0, rotate_deg=90)
    minx, miny, maxx, maxy = geom.bounds
    assert maxx - minx == pytest.approx(20)
    assert maxy - miny == pytest.approx(10)


def test_repeat_grid():
    instances = transforms.repeat(box(0, 0, 1, 1), count_x=2, count_y=3, dx_mm=10, dy_mm=20)
    assert len(instances) == 6
    origins = sorted((round(g.bounds[0]), round(g.bounds[1])) for g in instances)
    assert origins == [(0, 0), (0, 20), (0, 40), (10, 0), (10, 20), (10, 40)]
