"""mechanical/K-6311 — mast of a construction hoist with ties to the building."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-6311"


def _supports(count, span, wind, top):
    """Moments at base and ties, from equal spans with a hinge at the base."""
    size = count - 1  # ties below the top one
    if size == 0:
        return [0.0, top]
    c, d = [0.0] * size, [0.0] * size
    for i in range(size):
        right = -wind * span**2 / 2.0 - (top if i == size - 1 else 0.0)
        pivot = 4.0 - (c[i - 1] if i else 0.0)
        c[i] = 1.0 / pivot
        d[i] = (right - (d[i - 1] if i else 0.0)) / pivot
    inner = [0.0] * size
    for i in reversed(range(size)):
        inner[i] = d[i] - (c[i] * inner[i + 1] if i < size - 1 else 0.0)
    return [0.0, *inner, top]


def _reactions(moments, span, wind, tip):
    """Forces of the ties from the lowest to the top one."""
    n = len(moments) - 1
    out = [wind * span + (moments[i - 1] - 2.0 * moments[i] + moments[i + 1]) / span for i in range(1, n)]
    return [*out, tip + wind * span / 2.0 + (moments[n - 1] - moments[n]) / span]


def _formula(v, ctx):
    ties, span, free = round(v["ties"]), v["tie_spacing"], v["free_length"]
    if v["cage_height"] > free:
        raise CalcError("invalid_value", f"{CALC_ID}: the cage is above the mast.", hint="Lower cage_height.")
    weight = (v["cage_mass"] + v["load_mass"]) * GRAVITY * v["load_factor"]  # kN
    wind, push = v["mast_wind"], v["cage_wind"]
    away = weight * v["cage_offset"] + push * v["cage_height"] + wind * free**2 / 2.0
    along = weight * v["side_offset"]
    first = _supports(ties, span, wind, -away)
    second = _supports(ties, span, 0.0, -along)
    pull = _reactions(first, span, wind, push + wind * free)
    side = _reactions(second, span, 0.0, 0.0)
    line = v["mast_mass"] * GRAVITY / 1000.0  # kN/m
    axial = weight + line * free
    wide = v["leg_spacing"]
    bend = (away + along) / (2.0 * wide)
    base = weight + line * (ties * span + free)
    out = {
        "top_moment": away,
        "side_moment": along,
        "leg_force": axial / 4.0 + bend,
        "least_leg_force": axial / 4.0 - bend,
        "tie_pull": pull[-1],
        "next_tie": pull[-2] if ties > 1 else None,
        "tie_side_force": side[-1],
        "base_load": base,
        "base_leg_force": base / 4.0,
        "roller_force": weight * abs(v["cage_offset"] - v["rack_offset"]) / v["roller_distance"],
    }
    if out["least_leg_force"] < 0.0:
        ctx.warn("leg_pull", "One leg of the mast is pulled. The bolts between the mast sections must hold this pull.")
    return {k: x for k, x in out.items() if x is not None}


register(
    Calculation(
        id=CALC_ID,
        name="Construction hoist: mast, ties and guide rollers",
        version="1.0.0",
        summary="Mast of a construction hoist with a cage beside it: moments at the top tie, forces in the legs of the mast, pull and side force of the wall ties, load at the base and force on the guide rollers.",
        keywords=(
            "construction hoist mast wall tie force",
            "rack and pinion hoist mast moment",
            "builders hoist cage eccentric load",
            "mast climbing lift tie reaction",
            "施工升降机 导轨架 受力",
            "施工电梯 附墙架 拉力",
            "升降机 吊笼 偏心 弯矩",
            "施工升降机 标准节 立管 力",
        ),
        inputs=(
            positive("cage_mass", "Mass of the cage with its drive.", "t", "m_c"),
            positive("load_mass", "Mass of the people and goods in the cage.", "t", "m_Q"),
            Param(
                "load_factor",
                "Factor on cage and load for moving and braking, from the maker or a code.",
                unit="1",
                symbol="ψ",
                default=1.0,
                default_reason="no factor",
                hard_min=1.0,
                hard_max=3.0,
            ),
            positive(
                "cage_offset",
                "Distance from the mast axis to the common centre of mass of cage and load, in the direction of the cage.",
                "m",
                "e",
            ),
            optional_zero(
                "side_offset",
                "Distance of this centre at a right angle to e, from goods that stand at one end of the cage.",
                "m",
                "s",
                "centred load",
            ),
            optional_zero(
                "rack_offset",
                "Distance from the mast axis to the rack, towards the cage.",
                "m",
                "e_r",
                "rack at the axis",
            ),
            positive("roller_distance", "Vertical distance of the guide rollers at the cage.", "m", "a"),
            Param(
                "ties", "Number of wall ties.", unit="1", symbol="n", required=True, whole=True, hard_min=1, hard_max=60
            ),
            positive("tie_spacing", "Distance of the ties, also from the base to the lowest one.", "m", "L"),
            positive("free_length", "Length of the mast above the top tie.", "m", "h"),
            optional_zero(
                "cage_height", "Height of the middle of the cage above the top tie.", "m", "z", "cage at the top tie"
            ),
            positive("mast_mass", "Mass of the mast for each metre.", "kg/m", "q"),
            positive(
                "leg_spacing", "Distance of the mast legs from axis to axis, square mast with four legs.", "m", "b"
            ),
            optional_zero(
                "mast_wind", "Wind on the mast in the direction of e, for each metre.", "kN/m", "w", "no wind"
            ),
            optional_zero("cage_wind", "Wind force on the cage in the same direction.", "kN", "W", "no wind"),
        ),
        outputs=(
            Output("leg_force", "Largest push in a leg at the top tie.", "kN", "F"),
            Output("least_leg_force", "Smallest push there. Negative: the leg is pulled.", "kN", "F_m"),
            Output("tie_pull", "Force of the top tie in the direction of e.", "kN", "A"),
            Output("next_tie", "Force of the tie below. Negative: it acts the other way.", "kN", "A_2"),
            Output("tie_side_force", "Force of the top tie to the side.", "kN", "A_s"),
            Output("top_moment", "Moment of the mast at the top tie.", "kN*m", "M"),
            Output("side_moment", "Moment there to the side.", "kN*m", "M_s"),
            Output("base_load", "Load of the whole mast on its base.", "kN", "V"),
            Output("base_leg_force", "Load of one leg at the base.", "kN", "F_b"),
            Output("roller_force", "Force of the upper or lower guide rollers.", "kN", "R"),
        ),
        formulas=(
            "G = ψ·(m_c + m_Q)·g, M = G·e + W·z + w·h²/2, M_s = G·s",
            "X_{i−1} + 4·X_i + X_{i+1} = −w·L²/2, X_0 = 0, X_n = −M",
            "A = W + w·h + w·L/2 + (X_{n−1} + M)/L, A_2 = w·L + (X_{n−2} − 2·X_{n−1} − M)/L",
            "A_s: the same with w = W = 0 and M_s",
            "F = (G + q·g·h)/4 + (M + M_s)/(2·b), F_m = (G + q·g·h)/4 − (M + M_s)/(2·b)",
            "V = G + q·g·(n·L + h), F_b = V/4",
            "R = G·|e − e_r|/a",
        ),
        assumptions=(
            "One cage, which stands above the top tie. This is the worst place for the mast.",
            "The mast is a beam on stiff ties with a hinge at the base. Its legs share the load like a square with four points.",
            "The wind pushes the same way as the offset of the cage pulls.",
        ),
        limitations=(
            "Two cages with different loads need both cases: both cages at the top, and one at the top with the other at the base.",
            "The bend of the mast under its own axial load is left out. A long free end needs a check with it.",
            "Check the legs between the nodes, the diagonals, the bolts and the ties as well.",
            "Also check the storm case with the cage at the base and the full wind on the mast.",
        ),
        sources=(STATICS,),
        related=(
            "mechanical/K-5201",
            "mechanical/K-5203",
            "mechanical/K-5009",
        ),
        formula=_formula,
    )
)
