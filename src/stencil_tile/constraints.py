"""Validation: no overlaps, minimum distance between shapes, checked across wrap-around."""

from dataclasses import dataclass

from shapely import affinity

from .tiling import wrap_offsets

EPSILON = 1e-9


@dataclass
class Violation:
    message: str


def validate(
    instances: list, width_mm: float, height_mm: float, min_distance_mm: float
) -> list:
    """Return a list of human-readable violation messages (empty when valid)."""
    errors = []
    offsets = wrap_offsets(width_mm, height_mm)
    for i in range(len(instances)):
        for j in range(i, len(instances)):
            for dx, dy in offsets:
                if i == j and dx == 0 and dy == 0:
                    continue
                other = (
                    affinity.translate(instances[j], dx, dy) if (dx or dy) else instances[j]
                )
                distance = instances[i].distance(other)
                if distance < EPSILON:
                    errors.append(
                        f"shapes #{i + 1} and #{j + 1} overlap or touch "
                        f"(wrap offset {dx:g},{dy:g})"
                    )
                elif distance < min_distance_mm:
                    errors.append(
                        f"shapes #{i + 1} and #{j + 1} are closer than "
                        f"{min_distance_mm:g} mm: {distance:.2f} mm "
                        f"(wrap offset {dx:g},{dy:g})"
                    )
    return errors
