# Plan: stencil-tile

## Goal

Python program that turns 1–5 input SVG shapes plus a YAML config into a seamless SVG tile
(default 450 × 450 mm) for a stencil cutter, plus a 2×2 tiled preview for visual verification.

## Pipeline

`SVG shapes + YAML config → validation → seamless tile SVG + 2×2 preview`

## Modules

| Module | Responsibility |
|---|---|
| `config.py` | Load YAML/JSON: tile size, min distance, shape files, placements |
| `shapes.py` | Parse static SVG into polygon geometry (mm) |
| `transforms.py` | Per-placement scale / mirror / rotate / translate, plus grid repetition |
| `tiling.py` | Wrap-around duplication (toroidal tiling) and clipping to the tile |
| `constraints.py` | Validate no overlaps and ≥ min distance, using toroidal distance |
| `render.py` | Serialize tile SVG (physical units) and 2×2 preview |
| `cli.py` | Entry point: `stencil-tile config.yaml -o out/` |

## Config format

```yaml
tile: { width_mm: 450, height_mm: 450 }
min_distance_mm: 3
shapes: [circle.svg, star.svg]
placements:
  - shape: circle.svg
    x_mm: 100
    y_mm: 200
    rotate_deg: 45
    mirror: true
    scale: 1.5
```

Placement semantics: the shape is centered on its centroid, then scaled, mirrored, and rotated
about the centroid, and finally translated so its centroid lands at `(x_mm, y_mm)`.

## Algorithms

- **Wrap-around**: every placed instance is replicated over a 3×3 neighborhood of tiles; the tile
  content is the intersection with the base tile, so shapes crossing an edge reappear on the
  opposite edge.
- **Validation**: pairwise checks over all wrap offsets; toroidal distance = minimum distance
  across offsets. Overlap or distance below `min_distance_mm` → tile rejected with an explanation.

## Outputs

- `tile.svg` — single seamless tile, `width="450mm" height="450mm" viewBox="0 0 450 450"`,
  filled paths with `fill-rule="evenodd"`.
- `preview_2x2.svg` — four copies of the tile for visual seam checking.

## Assumptions & limits

- Input SVG units are interpreted as millimeters (per-shape `scale` available).
- Static SVG only: paths, primitives, groups, transforms, styles. Scripts and external
  references are rejected with an error.
- Shapes are assumed not to enclose islands of stencil material; no bridge handling.
- Placement is user-specified; the tool validates rather than searches. Auto-placement can be
  added later as an optional module.

## Extensibility

Config-first: tile size, spacing, transforms, and placements are data, not code. Modules are
separate so new shape sources, transforms, validators, or placement algorithms can be added
without rewrites.
