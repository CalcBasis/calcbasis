"""mechanical/C-3305 — Tilt and settlement of a rigid rectangular footing (elastic theory)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._bearing import gec3
from ._gb import SCOPE_FREE as SCOPE
from ._gb import positive, zero

CALC_ID = "mechanical/C-3305"


def _formula(v, ctx):
    b, length = v["width"], v["length"]
    load, mb, ml = v["load"], v["moment_b"], v["moment_l"]
    if b / 2.0 <= mb / load or length / 2.0 <= ml / load:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the resultant lies outside the base.",
            hint="Make the base larger, add weight, or reduce the moments.",
        )
    short, long = min(b, length), max(b, length)
    nu = v["poisson_ratio"]
    base = v["modulus"] / (2.0 * (1.0 + nu)) / (1.0 - nu)
    down = base * long * (0.73 + 1.54 * (short / long) ** 0.75)
    across = base * (long * short**3 / 12.0) ** 0.75 * (long / short) ** 0.25 * (2.4 + 0.5 * short / long)
    along = base * (short * long**3 / 12.0) ** 0.75 * 3.0 * (long / short) ** 0.15
    kb, kl = (across, along) if b <= length else (along, across)
    centre = 1000.0 * load / down
    tilt_b, tilt_l = mb / kb, ml / kl
    edge = 1000.0 * (tilt_b * b + tilt_l * length) / 2.0
    if mb / load / b + ml / load / length > 1.0 / 6.0 * (1.0 + 1e-9):
        ctx.warn("edge_lifts", "One edge has no pressure. The footing then tilts more than this linear theory gives.")
    result = {
        "centre_settlement": centre,
        "tilt_b": tilt_b,
        "tilt_l": tilt_l,
        "largest_settlement": centre + edge,
        "smallest_settlement": centre - edge,
        "vertical_stiffness": down,
        "rotation_stiffness_b": kb,
        "rotation_stiffness_l": kl,
    }
    limit = v["tilt_limit"]
    if limit is not None:
        result["utilization"] = 100.0 * max(tilt_b, tilt_l) / limit
        if max(tilt_b, tilt_l) > limit * (1.0 + 1e-9):
            ctx.warn("tilt_too_large", f"The tilt of {max(tilt_b, tilt_l):.3g} is above the limit of {limit:g}.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Tilt and settlement of a rigid rectangular footing (elastic theory)",
        version="1.0.0",
        summary="Settlement of the centre, tilt in both directions and settlement of the corners of a rigid rectangular footing under a load and moments, from the elastic stiffnesses of Gazetas.",
        keywords=(
            "footing rotation",
            "tilt",
            "rocking stiffness",
            "rotational stiffness",
            "elastic half-space",
            "eccentric load",
            "Gazetas",
            "基础倾斜",
            "转动刚度",
            "偏心荷载",
            "刚性基础沉降",
            "弹性半空间",
        ),
        inputs=(
            positive("load", "Vertical load that causes the settlement.", "kN", "N"),
            zero("moment_b", "Moment that tilts the footing along width.", "kN*m", "M_B", "no moment along width"),
            zero("moment_l", "Moment that tilts the footing along length.", "kN*m", "M_L", "no moment along length"),
            positive("width", "Side of the base.", "m", "B"),
            positive("length", "Other side of the base.", "m", "L"),
            positive(
                "modulus",
                "Young's modulus of the ground: undrained for wind and quick loads, drained for lasting loads.",
                "kPa",
                "E",
            ),
            Param(
                "poisson_ratio",
                "Poisson's ratio of the ground, 0.5 for undrained clay.",
                unit="1",
                symbol="ν",
                hard_min=0.0,
                hard_max=0.5,
            ),
            positive("tilt_limit", "Allowed tilt, for a check.", "1", "θ_a", False, hard_max=0.1),
        ),
        outputs=(
            Output("centre_settlement", "Settlement of the centre.", "mm", "s_0"),
            Output("tilt_b", "Tilt along width, as a slope.", "1", "θ_B"),
            Output("tilt_l", "Tilt along length, as a slope.", "1", "θ_L"),
            Output("largest_settlement", "Settlement of the lowest corner.", "mm", "s_max"),
            Output("smallest_settlement", "Settlement of the opposite corner; negative means it rises.", "mm", "s_min"),
            Output("vertical_stiffness", "Load for one metre of settlement.", "kN/m", "K_z"),
            Output("rotation_stiffness_b", "Moment for a tilt of 1 along width.", "kN*m", "K_B"),
            Output("rotation_stiffness_l", "Moment for a tilt of 1 along length.", "kN*m", "K_L"),
            Output("utilization", "Larger tilt over the allowed one.", "percent", "η"),
        ),
        formulas=(
            "G = E/(2·(1 + ν)), b = min(B, L), l = max(B, L)",
            "K_z = G·l/(1 − ν)·(0.73 + 1.54·(b/l)^0.75)",
            "along b: K = G/(1 − ν)·(l·b³/12)^0.75·(l/b)^0.25·(2.4 + 0.5·b/l)",
            "along l: K = G/(1 − ν)·(b·l³/12)^0.75·3·(l/b)^0.15",
            "s_0 = N/K_z, θ_B = M_B/K_B, θ_L = M_L/K_L",
            "s_max, s_min = s_0 ± (θ_B·B + θ_L·L)/2",
        ),
        assumptions=(
            "The footing is rigid and lies on the surface of an elastic ground of great depth, with one modulus. Its depth below the ground is left out, on the safe side.",
            "The base stays in contact everywhere.",
        ),
        limitations=(
            SCOPE,
            "Clay settles further with time by consolidation; layered ground needs settlements layer by layer at both edges.",
            "The result is as good as the modulus. Moduli from small vibrations are far too stiff for lasting loads.",
        ),
        sources=(
            gec3(
                "9.5.2 and Figure 9-5",
                "Stiffness of a rigid rectangular footing on an elastic half space, after Gazetas (1991).",
            ),
        ),
        related=(
            "mechanical/C-3101",
            "mechanical/C-3302",
            "mechanical/C-2007",
            "mechanical/C-2001",
        ),
        formula=_formula,
    )
)
