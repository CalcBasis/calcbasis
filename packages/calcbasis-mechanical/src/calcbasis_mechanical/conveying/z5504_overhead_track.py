"""mechanical/Z-5504 — track beam below a row of moving loads."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import MOVING_TRAIN, scope_error

CALC_ID = "mechanical/Z-5504"


def _formula(v, ctx):
    span, load, gap, own = v["span"], v["load"], v["spacing"], v["line_load"]
    if span / gap > 200.0:
        raise scope_error(CALC_ID, "more than 200 loads stand on the span.", "Treat them as an even load.")
    best, count = 0.0, 1
    for n in range(1, int(span / gap) + 2):
        shift = 0.0 if n % 2 else gap / 2.0  # resultant to the load below which the moment is wanted
        here = span / 2.0 - shift / 2.0  # that load, from the nearer support
        before = (n - 1) // 2  # loads between that support and it
        behind = n - 1 - before
        if before * gap > here or behind * gap > span - here:
            continue
        moment = n * load / span * here * here - load * gap * before * (before + 1) / 2.0
        if moment > best * (1.0 + 1e-12):
            best, count = moment, n
    stiff = v["modulus"] * v["moment_of_inertia"] / 100.0  # kN·m²

    def middle(offset):  # deflection at midspan with one load at offset from it, others every gap
        total, k = 0.0, 0
        while offset + k * gap < span / 2.0:
            near = span / 2.0 - offset - k * gap
            sides = 1.0 if offset == 0.0 and k == 0 else 2.0
            total += sides * load * near * (3.0 * span**2 - 4.0 * near**2) / 48.0
            k += 1
        return total / stiff

    sag = 1000.0 * (max(middle(0.0), middle(gap / 2.0)) + 5.0 * own * span**4 / 384.0 / stiff)
    moment = best + own * span**2 / 8.0
    hanger, k = load, 1
    while k * gap < span:
        hanger += 2.0 * load * (1.0 - k * gap / span)
        k += 1
    module = v["section_modulus"]
    out = {
        "load_moment": best,
        "moment": moment,
        "stress": 1000.0 * moment / module,
        "loads_at_moment": float(count),
        "deflection": sag,
        "hanger_load": hanger + own * span,
    }
    if v["allowed_stress"] is not None:
        out["stress_ratio"] = out["stress"] / v["allowed_stress"]
        bear = v["allowed_stress"] * module / 1000.0
        # own·L²/8 + load·L/4 = bear
        out["longest_span"] = 2.0 * bear / (load / 4.0 + math.sqrt(load**2 / 16.0 + own * bear / 2.0))
        if out["stress_ratio"] > 1.0 + 1e-9:
            ctx.warn("overstressed", "The stress is above the allowed one: add hangers.")
    if v["deflection_ratio"] is not None:
        out["deflection_use"] = sag * v["deflection_ratio"] / (1000.0 * span)
        if out["deflection_use"] > 1.0 + 1e-9:
            ctx.warn("too_soft", "The deflection is above the allowed one.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Track beam below a row of moving loads",
        version="1.0.0",
        summary="Largest bending moment and deflection of a track beam between two hangers while a row of equal loads passes, its stress with its own weight, and the largest load of a hanger.",
        keywords=(
            "track beam",
            "monorail beam",
            "moving loads",
            "hanger spacing",
            "deflection",
            "轨道梁",
            "移动载荷",
            "吊点间距",
            "悬挂轨道",
            "挠度",
        ),
        inputs=(
            Param("span", "Distance between two hangers.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "load",
                "Force of one trolley with its load.",
                unit="kN",
                symbol="P",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("spacing", "Distance of the loads.", unit="m", symbol="p", hard_min=0.0, hard_min_exclusive=True),
            Param("line_load", "Weight per length of track and chain.", unit="kN/m", symbol="g_0", hard_min=0.0),
            Param(
                "moment_of_inertia",
                "Second moment of area of the track.",
                unit="cm**4",
                symbol="I",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "section_modulus",
                "Section modulus of the track.",
                unit="cm**3",
                symbol="W",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "modulus",
                "Modulus of elasticity.",
                unit="GPa",
                symbol="E",
                required=False,
                default=206.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowed_stress",
                "Allowed bending stress.",
                unit="MPa",
                symbol="σ_zul",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "deflection_ratio",
                "Allowed span over deflection.",
                symbol="n_y",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("load_moment", "Largest moment of the moving loads.", "kN*m", "M_P"),
            Output("moment", "The same with the own weight.", "kN*m", "M"),
            Output("stress", "Bending stress.", "MPa", "σ"),
            Output("loads_at_moment", "Loads on the span at the largest moment.", "1", "n"),
            Output("deflection", "Largest deflection in the middle.", "mm", "y"),
            Output("hanger_load", "Largest load of a hanger between two equal spans.", "kN", "R"),
            Output("stress_ratio", "Stress over the allowed one.", "1", "u_σ"),
            Output("deflection_use", "Deflection over the allowed one.", "1", "u_y"),
            Output("longest_span", "Span at which one load alone and the weight reach the allowed stress.", "m", "L_1"),
        ),
        formulas=(
            "M_P = max over n of the moment below the load next to midspan",
            "e = 0 for odd n, p/2 for even n; m = loads on the shorter side",
            "M = M_P + g_0·L²/8, σ = 1000·M/W",
            "y = Σ P·b·(3·L² − 4·b²)/(48·E·I) + 5·g_0·L⁴/(384·E·I)",
            "R = P·(1 + 2·Σ_(i·p<L) (1 − i·p/L)) + g_0·L",
        ),
        assumptions=(
            "Each span is a simple beam. Joints that carry bending make it stiffer.",
            "The row of loads is long, and all loads are equal.",
        ),
        limitations=(
            "The wheels also bend the lower flange of the track, which often decides: see mechanical/K-1111 and the flange checks of the crane girders.",
            "Sideways buckling of the beam needs its own check for long spans.",
        ),
        sources=(MOVING_TRAIN,),
        related=(
            "mechanical/Z-5502",
            "mechanical/Z-5503",
            "mechanical/Z-9101",
            "mechanical/K-1111",
        ),
        formula=_formula,
    )
)
