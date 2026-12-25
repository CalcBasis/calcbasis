"""Rules of GB 50367 that the calculations of strengthened concrete members share."""

from __future__ import annotations

import itertools
from collections.abc import Callable

from calcbasis import CalcError, Param

from ..foundations._gb import _LIBRARY, _MOHURD, _read, positive

SCOPE_STRENGTHEN = (
    "Follows GB 50367-2013. Its clauses on materials and use that GB 55021-2021 replaced are not used here."
)
SPARE = "If glued parts fail, for example in a fire, the old member must still carry 1.2 to 1.5 times the dead load (3.2.4)."
gb50367 = _read(
    "GB 50367-2013, Code for design of strengthening concrete structure", _MOHURD, 2013, _LIBRARY + "6c2971867f.html"
)
CRUSH = 0.0033  # ε_cu
STEEL_MODULUS = 2.0e5  # MPa, of the old bars
OLD_CONCRETE = Param(
    "old_concrete_strength",
    "Design compressive strength of the old concrete, from tests on the member. Up to 23.1 MPa (C50).",
    unit="MPa",
    symbol="f_c0",
    hard_min=5.9,
    hard_max=23.1,
)
OLD_TENSION = Param(
    "old_tension_strength",
    "Design tensile strength of the old concrete.",
    unit="MPa",
    symbol="f_t0",
    hard_min=0.6,
    hard_max=1.89,
)
OLD_STEEL = positive("old_steel_strength", "Design strength of the old bars.", "MPa", "f_y0")
LAYERS = Param(
    "bar_layers",
    "The old tension bars lie in one layer or in two.",
    kind="choice",
    choices=("one", "two"),
    default="one",
    default_reason="usual for slabs and small beams",
)
# α_sp and α_f of tables 9.2.9 and 10.2.8 over ρ_te
RATIOS = (0.007, 0.010, 0.020, 0.030, 0.040, 0.060)
LAG = {"one": (0.70, 0.90, 1.15, 1.20, 1.25, 1.30), "two": (0.75, 1.00, 1.25, 1.30, 1.35, 1.40)}


def old_limit(strength: float) -> float:
    """ξ_b of the old section, concrete up to C50."""
    return 0.8 / (1.0 + strength / (STEEL_MODULUS * CRUSH))


def lag_factor(ratio: float, layers: str) -> float:
    """Table value for ρ_te, linear between the columns."""
    values = LAG[layers]
    if ratio <= RATIOS[0]:
        return values[0]
    for (x0, y0), (x1, y1) in itertools.pairwise(zip(RATIOS, values, strict=True)):
        if ratio <= x1:
            return y0 + (y1 - y0) * (ratio - x0) / (x1 - x0)
    return values[-1]


def lag_strain(moment: float, area: float, h0: float, b: float, h: float, layers: str) -> float:
    """Strain that is already in the concrete face when the plate or sheet is glued on. moment in N·mm."""
    return lag_factor(area / (0.5 * b * h), layers) * moment / (STEEL_MODULUS * area * h0)


def root(balance: Callable[[float], float], low: float, high: float) -> float:
    """Zero of a rising function."""
    for _ in range(100):
        middle = 0.5 * (low + high)
        if balance(middle) < 0.0:
            low = middle
        else:
            high = middle
    return 0.5 * (low + high)


def old_strength(b: float, h0: float, top: float, stress: float, pull: float, push: float, limit: float) -> float:
    """Bending strength of the old section in N·mm. pull and push are the forces of the bars."""
    x = min((pull - push) / (stress * b), limit * h0)
    if push > 0.0 and x < 2.0 * top:
        return pull * (h0 - top)
    return stress * b * x * (h0 - x / 2.0) + push * (h0 - top)


def glued_bending(
    v: dict, calc_id: str, force: float, full_strain: float, lag: float, top_force: float = 0.0
) -> dict[str, float | bool]:
    """Bending strength with a plate or sheet on the tension face (9.2.3, 10.2.3).

    force is the pull of the plate or sheet at full strength, full_strain its strain then, top_force the force of a plate on
    the compression face.
    """
    b, h, h0, top, stress = v["width"], v["depth"], v["effective_depth"], v["top_bar_edge"], v["old_concrete_strength"]
    if h0 >= h or top >= h0:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: effective_depth must be below depth, and top_bar_edge below effective_depth.",
            hint="Measure both from the compression face.",
        )
    pull, push = v["old_steel_strength"] * v["bars"], v["old_steel_strength"] * v["top_bars"]
    limit = old_limit(v["old_steel_strength"])

    def use(x: float) -> float:
        return min(max((0.8 * CRUSH * h / x - CRUSH - lag) / full_strain, 0.0), 1.0)

    x = root(lambda x: stress * b * x - use(x) * force - pull + push + top_force, 1e-6 * h, 2.0 * h)
    most = 0.85 * limit * h0
    capped = x > most
    if capped:
        x = most
    if (push > 0.0 or top_force > 0.0) and x < 2.0 * top:
        x = 2.0 * top
        strength = use(x) * force * (h - top) + pull * (h0 - top) + top_force * top
    else:
        strength = stress * b * x * (h - x / 2.0) + push * (h - top) + top_force * h - pull * (h - h0)
    before = old_strength(b, h0, top, stress, pull, push, limit)
    return {
        "x": x,
        "most": most,
        "use": use(x),
        "strength": strength,
        "before": before,
        "counted": min(strength, 1.4 * before),
        "capped": capped,
    }
