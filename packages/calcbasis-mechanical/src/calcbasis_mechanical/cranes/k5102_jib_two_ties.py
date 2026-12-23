"""mechanical/K-5102 — tower crane jib on two ties."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Source, register

from ._common import optional_zero, positive

CALC_ID = "mechanical/K-5102"
STEPS = 2000


def _formula(v, ctx):
    length, near, far = v["jib_length"], v["near_tie"], v["far_tie"]
    if not near < far <= length:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the ties must follow each other along the jib.",
            hint="near_tie must be smaller than far_tie, and far_tie not larger than jib_length.",
        )
    reach = v["trolley_reach"] if v["trolley_reach"] is not None else length
    if reach > length:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the trolley runs beyond the end of the jib.",
            hint="trolley_reach must not be larger than jib_length.",
        )
    modulus = v["elastic_modulus"] * 1e6
    stiff = modulus * v["jib_inertia"] * 1e-8
    weight, load = v["jib_weight"], v["trolley_load"]

    def tie(place: float, area: float) -> tuple[float, float]:
        run = place + v["apex_offset"]
        rope = math.hypot(run, v["apex_height"])
        sine = v["apex_height"] / rope
        return sine, rope / (modulus * area * 1e-4 * sine**2)

    sine1, soft1 = tie(near, v["near_area"])
    sine2, soft2 = tie(far, v["far_area"])
    share = near / far
    unit = near**2 * (far - near) ** 2 / (3.0 * stiff * far) + soft1 + soft2 * share**2

    def sag(x: float) -> float:
        """Deflection at the near tie from a unit force at x, on the far tie alone."""
        if x > far:
            beam = -(x - far) * near * (far**2 - near**2) / (6.0 * far)
        else:
            low, high = min(x, near), max(x, near)
            beam = low * (far - high) * (far**2 - low**2 - (far - high) ** 2) / (6.0 * far)
        return beam / stiff + soft2 * share * x / far

    over = length - far
    own_sag = (
        weight * near * (far**3 - 2.0 * far * near**2 + near**3) / 24.0
        - weight * over**2 / 2.0 * near * (far**2 - near**2) / (6.0 * far)
    ) / stiff + soft2 * share * weight * length**2 / (2.0 * far)
    own1 = own_sag / unit
    own2 = (weight * length**2 / 2.0 - own1 * near) / far

    def ties(x: float) -> tuple[float, float]:
        first = own1 + load * sag(x) / unit
        return first, own2 + (load * x - (first - own1) * near) / far

    def moment(at: float, x: float) -> float:
        """Moment at a section, bottom in tension positive, from the part beyond it."""
        first, second = ties(x)
        total = -weight * (length - at) ** 2 / 2.0 - load * max(x - at, 0.0)
        return total + first * max(near - at, 0.0) + second * max(far - at, 0.0)

    places = [reach * i / STEPS for i in range(STEPS + 1)]
    pulls = [ties(x) for x in places]
    pull1, pull2 = max(p[0] for p in pulls) / sine1, max(p[1] for p in pulls) / sine2
    inner = max(moment(x, x) for x in places if x <= near)
    outer = max((moment(x, x) for x in places if near <= x <= far), default=moment(far, 0.0))
    if min(p[0] for p in pulls) < 0.0 or min(p[1] for p in pulls) < 0.0:
        ctx.warn("tie_slack", "One tie goes slack for some places of the trolley. The results are then not valid.")
    press = max(p[0] * math.sqrt(1.0 / sine1**2 - 1.0) + p[1] * math.sqrt(1.0 / sine2**2 - 1.0) for p in pulls)
    end = ties(reach)
    return {
        "near_tie_force": pull1,
        "far_tie_force": pull2,
        "near_tie_empty": own1 / sine1,
        "far_tie_empty": own2 / sine2,
        "near_tie_end": end[0] / sine1,
        "far_tie_end": end[1] / sine2,
        "inner_moment": inner,
        "outer_moment": outer,
        "near_tie_moment": min(moment(near, x) for x in places),
        "far_tie_moment": moment(far, reach),
        "jib_compression": press,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Tower crane jib on two ties: forces and moments",
        version="1.0.0",
        summary="Pull in the two ties of a horizontal tower crane jib and its largest moments, from the stiffness of jib and ties, for a moving trolley.",
        keywords=(
            "tower crane jib two ties",
            "saddle jib double tie",
            "statically indeterminate jib",
            "jib pendant bars force share",
            "起重臂 双吊点",
            "塔吊 起重臂 双拉杆",
            "超静定 起重臂 拉杆",
        ),
        inputs=(
            positive("jib_length", "From the root pin to the end of the jib.", "m", "L"),
            positive("near_tie", "From the root pin to the near tie.", "m", "l_1"),
            positive("far_tie", "From the root pin to the far tie.", "m", "l_2"),
            positive("apex_height", "Height of the upper end of the ties above the axis of the jib.", "m", "h"),
            optional_zero(
                "apex_offset", "Upper end of the ties behind the root pin.", "m", "e", "straight above the pin"
            ),
            positive("near_area", "Area of the near tie.", "cm**2", "A_1"),
            positive("far_area", "Area of the far tie.", "cm**2", "A_2"),
            positive("jib_inertia", "Second moment of area of the jib for vertical bending.", "cm**4", "I"),
            positive("elastic_modulus", "Elastic modulus of jib and ties.", "GPa", "E"),
            optional_zero("jib_weight", "Weight of the jib per metre.", "kN/m", "q", "not counted"),
            positive("trolley_load", "Load with its dynamic factor, plus trolley and hook block.", "kN", "P"),
            positive(
                "trolley_reach",
                "Largest distance of the trolley with this load from the root pin. Empty: to the end of the jib.",
                "m",
                "x_max",
                required=False,
            ),
        ),
        outputs=(
            Output("near_tie_force", "Largest pull in the near tie.", "kN", "T_1"),
            Output("far_tie_force", "Largest pull in the far tie.", "kN", "T_2"),
            Output("near_tie_empty", "Pull in the near tie from the jib alone.", "kN", "T_10"),
            Output("far_tie_empty", "Pull in the far tie from the jib alone.", "kN", "T_20"),
            Output("near_tie_end", "Pull in the near tie with the trolley far out.", "kN", "T_1e"),
            Output("far_tie_end", "Pull in the far tie with the trolley far out.", "kN", "T_2e"),
            Output("inner_moment", "Largest moment between root and near tie, bottom in tension.", "kN*m", "M_1"),
            Output("outer_moment", "The same between the ties.", "kN*m", "M_2"),
            Output("near_tie_moment", "Lowest moment at the near tie. Negative: top in tension.", "kN*m", "M_a"),
            Output("far_tie_moment", "Moment at the far tie with the trolley far out.", "kN*m", "M_b"),
            Output("jib_compression", "Largest compression of the jib next to the root.", "kN", "N"),
        ),
        formulas=(
            "sin α_i = h/l_ti, l_ti = √((l_i + e)² + h²), f_i = l_ti/(E·A_i·sin² α_i)",
            "δ_11 = l_1²·(l_2 − l_1)²/(3·E·I·l_2) + f_1 + f_2·(l_1/l_2)²",
            "δ_P(x) = P·w(x) + f_2·(l_1/l_2)·P·x/l_2",
            "V_1 = (δ_P + δ_q)/δ_11, V_2 = (P·x + q·L²/2 − V_1·l_1)/l_2, T_i = V_i/sin α_i",
            "M(s) = V_1·(l_1 − s) + V_2·(l_2 − s) − q·(L − s)²/2 − P·(x − s), each term only while positive",
            "N = Σ T_i·cos α_i",
        ),
        assumptions=(
            "The jib is a beam with one section that turns freely at its root. The ties meet its axis.",
            "The ties are straight and just without slack before the jib puts its weight on them.",
            "The trolley is moved along the jib in small steps, and the worst place counts for each result.",
        ),
        limitations=(
            "The compression makes the jib shorter and adds to its bending. Both effects are left out.",
            "A tie that is too long or too short by a few millimetres changes the shares of the ties.",
            "Side forces, wind and the weight of the ties are left out. The largest values belong to different places of the trolley.",
        ),
        sources=(
            Source(
                title="Beam on a pin and two elastic ties",
                license_status="own_derivation",
                note="Force method with one unknown and the bending line of a beam, derived for this page and compared with a frame model.",
            ),
        ),
        related=("mechanical/K-5101", "mechanical/K-5103", "mechanical/K-5104"),
        formula=_formula,
    )
)
