"""Command line interface: stencil-tile config.yaml -o out/."""

import argparse
import sys
from pathlib import Path

from . import config as config_mod
from . import constraints, render, tiling, transforms
from .shapes import SvgShapeError, load_shape


def build_instances(cfg: config_mod.Config) -> list:
    cache = {}
    instances = []
    for placement in cfg.placements:
        if placement.shape not in cache:
            cache[placement.shape] = load_shape(cfg.base_dir / placement.shape)
        geom = transforms.place(
            cache[placement.shape],
            placement.x_mm,
            placement.y_mm,
            scale=placement.scale,
            mirror=placement.mirror,
            rotate_deg=placement.rotate_deg,
        )
        instances.extend(
            transforms.repeat(
                geom,
                count_x=placement.repeat.count_x,
                count_y=placement.repeat.count_y,
                dx_mm=placement.repeat.dx_mm,
                dy_mm=placement.repeat.dy_mm,
            )
        )
    return instances


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="stencil-tile",
        description="Generate a seamless SVG tile for stencil cutters from SVG shapes.",
    )
    parser.add_argument("config", help="YAML configuration file")
    parser.add_argument(
        "-o", "--out", default="out", help="output directory (default: out)"
    )
    args = parser.parse_args(argv)

    try:
        cfg = config_mod.load_config(args.config)
        instances = build_instances(cfg)
    except (config_mod.ConfigError, SvgShapeError, OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    errors = constraints.validate(
        instances, cfg.width_mm, cfg.height_mm, cfg.min_distance_mm
    )
    if errors:
        print("invalid tile:", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        return 1

    pieces = tiling.tile_content(instances, cfg.width_mm, cfg.height_mm)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    tile_file = out_dir / "tile.svg"
    preview_file = out_dir / "preview_2x2.svg"
    render.write_tile_svg(pieces, cfg.width_mm, cfg.height_mm, tile_file)
    render.write_preview_svg(pieces, cfg.width_mm, cfg.height_mm, preview_file)
    print(f"wrote {tile_file}")
    print(f"wrote {preview_file}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
