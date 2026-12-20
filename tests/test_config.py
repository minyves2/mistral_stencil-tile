from pathlib import Path

import pytest

from stencil_tile.config import ConfigError, load_config

EXAMPLES = Path(__file__).parent.parent / "examples"


def test_load_example():
    cfg = load_config(EXAMPLES / "config.yaml")
    assert cfg.width_mm == 450
    assert cfg.height_mm == 450
    assert cfg.min_distance_mm == 3
    assert len(cfg.placements) == 3
    star = cfg.placements[1]
    assert star.shape == "star.svg"
    assert star.rotate_deg == 15
    assert star.scale == 0.8
    assert star.mirror is False
    assert cfg.base_dir == (EXAMPLES / "config.yaml").parent


def test_missing_shapes_rejected(tmp_path):
    config = tmp_path / "bad.yaml"
    config.write_text("placements:\n  - {shape: a.svg, x_mm: 1, y_mm: 2}\n")
    with pytest.raises(ConfigError):
        load_config(config)


def test_placement_shape_must_be_listed(tmp_path):
    config = tmp_path / "bad2.yaml"
    config.write_text(
        "shapes: [a.svg]\nplacements:\n  - {shape: b.svg, x_mm: 1, y_mm: 2}\n"
    )
    with pytest.raises(ConfigError):
        load_config(config)


def test_placement_requires_coordinates(tmp_path):
    config = tmp_path / "bad3.yaml"
    config.write_text("shapes: [a.svg]\nplacements:\n  - {shape: a.svg}\n")
    with pytest.raises(ConfigError):
        load_config(config)
