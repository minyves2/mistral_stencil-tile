"""Load and validate the YAML configuration."""

from dataclasses import dataclass, field
from pathlib import Path

import yaml


class ConfigError(ValueError):
    pass


@dataclass
class Repeat:
    count_x: int = 1
    count_y: int = 1
    dx_mm: float = 0.0
    dy_mm: float = 0.0


@dataclass
class Placement:
    shape: str
    x_mm: float
    y_mm: float
    rotate_deg: float = 0.0
    mirror: bool = False
    scale: float = 1.0
    repeat: Repeat = field(default_factory=Repeat)


@dataclass
class Config:
    width_mm: float
    height_mm: float
    min_distance_mm: float
    shapes: list
    placements: list
    base_dir: Path


def _parse_placement(data, index, shapes):
    if not isinstance(data, dict) or not all(k in data for k in ("shape", "x_mm", "y_mm")):
        raise ConfigError(f"placement #{index + 1} needs 'shape', 'x_mm' and 'y_mm'")
    shape_name = str(data["shape"])
    if shape_name not in shapes:
        raise ConfigError(
            f"placement #{index + 1}: shape '{shape_name}' is not listed in 'shapes'"
        )
    rep = data.get("repeat") or {}
    return Placement(
        shape=shape_name,
        x_mm=float(data["x_mm"]),
        y_mm=float(data["y_mm"]),
        rotate_deg=float(data.get("rotate_deg", 0.0)),
        mirror=bool(data.get("mirror", False)),
        scale=float(data.get("scale", 1.0)),
        repeat=Repeat(
            count_x=int(rep.get("count_x", 1)),
            count_y=int(rep.get("count_y", 1)),
            dx_mm=float(rep.get("dx_mm", 0.0)),
            dy_mm=float(rep.get("dy_mm", 0.0)),
        ),
    )


def load_config(file) -> Config:
    file = Path(file)
    try:
        text = file.read_text(encoding="utf-8")
    except OSError as exc:
        raise ConfigError(f"cannot read config {file}: {exc}") from exc
    try:
        data = yaml.safe_load(text)
    except yaml.YAMLError as exc:
        raise ConfigError(f"invalid YAML in {file}: {exc}") from exc
    if not isinstance(data, dict):
        raise ConfigError("config root must be a mapping")

    tile = data.get("tile") or {}
    shapes = [str(s) for s in (data.get("shapes") or [])]
    placements_data = data.get("placements") or []
    if not shapes:
        raise ConfigError("config must list shape files in 'shapes'")
    if not placements_data:
        raise ConfigError("config must define at least one 'placement'")

    placements = [
        _parse_placement(p, i, shapes) for i, p in enumerate(placements_data)
    ]
    return Config(
        width_mm=float(tile.get("width_mm", 450)),
        height_mm=float(tile.get("height_mm", 450)),
        min_distance_mm=float(data.get("min_distance_mm", 3)),
        shapes=shapes,
        placements=placements,
        base_dir=file.parent,
    )
