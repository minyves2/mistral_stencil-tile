from pathlib import Path

from svgelements import SVG

from stencil_tile.cli import main

EXAMPLES = Path(__file__).parent.parent / "examples"


def test_example_generates_outputs(tmp_path):
    rc = main([str(EXAMPLES / "config.yaml"), "-o", str(tmp_path)])
    assert rc == 0
    tile = (tmp_path / "tile.svg").read_text(encoding="utf-8")
    preview = (tmp_path / "preview_2x2.svg").read_text(encoding="utf-8")
    assert 'width="450mm"' in tile
    assert 'height="450mm"' in tile
    assert 'width="900mm"' in preview
    # Main circle, star, and the edge-crossing circle in two pieces.
    assert tile.count("<path") >= 4
    SVG.parse(str(tmp_path / "tile.svg"))
    SVG.parse(str(tmp_path / "preview_2x2.svg"))


def test_overlapping_tile_rejected(tmp_path):
    circle = (EXAMPLES / "circle.svg").resolve()
    config = tmp_path / "overlap.yaml"
    config.write_text(
        f'shapes: ["{circle}"]\n'
        "placements:\n"
        f'  - {{shape: "{circle}", x_mm: 100, y_mm: 100}}\n'
        f'  - {{shape: "{circle}", x_mm: 120, y_mm: 100}}\n'
    )
    rc = main([str(config), "-o", str(tmp_path / "out")])
    assert rc == 1
    assert not (tmp_path / "out" / "tile.svg").exists()


def test_missing_config_returns_error(tmp_path):
    assert main([str(tmp_path / "nope.yaml")]) == 2
