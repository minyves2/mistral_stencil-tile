# mistral_stencil-tile

Generates seamless SVG tiles (default 450 × 450 mm) for stencil cutters from a small set of
input SVG shapes, plus a 2×2 tiled preview for visual seam checking.

See [docs/PLAN.md](docs/PLAN.md) for the full plan.

## Usage

```bash
pip install -e .
stencil-tile examples/config.yaml -o out/
# or without installing the script:
python -m stencil_tile examples/config.yaml -o out/
```

Outputs `out/tile.svg` (single seamless tile in physical mm units) and
`out/preview_2x2.svg` (four copies for seam checking). Shapes are written as filled paths
with `fill-rule="evenodd"`; cut contours are the path boundaries.

The tile is rejected (exit code 1) if shapes overlap or come closer than `min_distance_mm`.
Distances are checked across tile edges (wrap-around), so edge pairs are validated correctly.

## Configuration

See `examples/config.yaml`. Each placement centers its shape on the centroid, then scales,
mirrors, and rotates about the centroid, and finally translates the centroid to `(x_mm, y_mm)`.
An optional `repeat` block creates a grid of copies (`count_x`, `count_y`, `dx_mm`, `dy_mm`).

## Input SVG conventions

- Coordinates are interpreted as millimeters. Keep `width`/`height` consistent with `viewBox`
  (or leave them unitless) so no extra scaling is applied.
- Supported: `path`, `rect`, `circle`, `ellipse`, `polygon`, including groups and transforms.
  Open paths are closed automatically; nested rings become holes (even-odd).
- Not supported: `line`, open `polyline`, `text`, `image`, `use`.

## Development

```bash
python -m venv .venv
.venv/bin/pip install -e . pytest
.venv/bin/python -m pytest
```
