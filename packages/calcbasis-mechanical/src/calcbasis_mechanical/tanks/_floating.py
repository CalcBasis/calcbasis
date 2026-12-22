"""Shared rules of floating roofs: rainwater, flooded compartments and sources (API 650, Appendices C and H)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Param

from ._common import WATER, positive

LIGHTEST_LIQUID = 0.7  # C.3.4.1 and H.4.2.1.1
RAIN = 250.0  # mm in 24 hours, C.3.4.1 a
STEEL = 7850.0  # kg/m³
SMALL_ROOF = 6.0  # m, up to here one flooded compartment can be agreed
OWN_STATICS = (
    "The standard names the load cases but no formulas. The equations here are plain statics of a stiff floating body for "
    "small angles."
)

ROOF_DIAMETER = positive("roof_diameter", "Outside diameter of the floating roof.", "m", "D_r")
TANK_DIAMETER = positive("tank_diameter", "Inside diameter of the tank. Rain falls on the full area.", "m", "D")
GRAVITY_INPUT = positive("specific_gravity", "Specific gravity of the product, water = 1.", None, "G", hard_max=3.0)
COMPARTMENTS = positive(
    "compartments", "Number of equal compartments around the outer ring.", None, "n", whole=True, hard_max=200.0
)
RIM = positive("rim_height", "Height of the outer rim above the underside of the roof.", "mm", "h_r")
FLOODED = Param(
    "flooded_compartments",
    "Neighbouring compartments that are punctured. One needs an agreement and a roof of 6 m or less.",
    kind="choice",
    choices=("two", "one"),
    default="two",
    default_reason="API 650, C.3.4.1 b",
)


def product_density(gravity: float) -> float:
    """Density for the buoyancy: the product, but not more than 700 kg/m³."""
    return min(gravity, LIGHTEST_LIQUID) * WATER


def fail(calc_id: str, message: str, hint: str, code: str = "invalid_value"):
    raise CalcError(code, f"{calc_id}: {message}", hint=hint)


def check_plan(calc_id: str, v: dict, ring: float) -> None:
    """Roof inside the tank, a ring that fits, enough compartments, and the rule for one flooded compartment."""
    if v["roof_diameter"] > v["tank_diameter"]:
        fail(calc_id, "the roof is wider than the tank.", "Compare roof_diameter and tank_diameter.")
    if 2.0 * ring >= v["roof_diameter"]:
        fail(calc_id, "the outer ring is wider than half the roof.", "The ring width is measured along the radius.")
    if v["compartments"] < 4:
        fail(calc_id, "the outer ring needs at least 4 compartments.", "Count the compartments of the outer ring.")
    if v["flooded_compartments"] == "one" and v["roof_diameter"] > SMALL_ROOF * (1.0 + 1e-9):
        fail(calc_id, "one flooded compartment is only for roofs up to 6 m.", "Use two.", "out_of_scope")


def flooded_float(load: float, density: float, outer: float, inner: float, disc: bool, angle: float) -> dict:
    """Draft and tilt of a disc or ring (radii in m) that lost the buoyancy of one sector of its outer ring.

    The load (kg) acts in the centre. The sector spans `angle` (rad) between the radii `inner` and `outer`.
    """
    area = math.pi * (outer**2 - (0.0 if disc else inner**2))
    second = math.pi / 4.0 * (outer**4 - (0.0 if disc else inner**4))
    lost = angle / 2.0 * (outer**2 - inner**2)
    left = area - lost
    offset = 2.0 / 3.0 * math.sin(angle / 2.0) * (outer**3 - inner**3) / left
    lost_second = (outer**4 - inner**4) / 4.0 * (angle / 2.0 + math.sin(angle) / 2.0)
    stiffness = second - lost_second - left * offset**2
    mean = load / (density * left)
    slope = load * offset / (density * stiffness)
    return {
        "area": left,
        "offset": offset,
        "mean": mean,
        "slope": slope,
        "deepest": mean + slope * (outer + offset),
        "shallowest": mean - slope * (outer - offset),
    }
