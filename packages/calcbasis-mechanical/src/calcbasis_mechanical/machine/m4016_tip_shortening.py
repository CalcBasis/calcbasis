"""mechanical/M-4016 — tip diameters of a gear pair that keep the tip clearance."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._gear import ADDENDUM, INVOLUTE, ISO_53, PAIR, gear, working_angle
from ._strength import optional

CALC_ID = "mechanical/M-4016"
CLEARANCE = Source(
    title="Tip clearance of a gear pair with profile shift",
    license_status="own_derivation",
    note="Without backlash the centre distance grows less than the sum of the profile shifts. The teeth then reach deeper into the "
    "gaps, by k·m_n with k = x_1 + x_2 − y. The tip may reach to c*·m_n above the root circle of the mating gear.",
)


def _formula(v, ctx):
    first, second = gear(CALC_ID, v, "teeth_1", "profile_shift_1"), gear(CALC_ID, v, "teeth_2", "profile_shift_2")
    module = first.m_n
    base = (first.d_b + second.d_b) / 2.0
    tight = base / math.cos(working_angle(first, second))
    distance = v["centre_distance"] or tight
    if distance < tight * (1.0 - 1e-6):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: at a centre distance of {distance:.6g} mm the teeth jam.",
            hint=f"With these profile shifts the least centre distance is {tight:.6g} mm.",
        )
    pair, clear = (first, second), v["clearance_coefficient"] * module
    roots = [g.d - 2.0 * module * (v["dedendum_coefficient"] - g.x) for g in pair]
    full = [g.d + 2.0 * module * (v["addendum_coefficient"] + g.x) for g in pair]
    most = [2.0 * (distance - clear) - roots[1 - i] for i in (0, 1)]
    tips = [min(a, b) for a, b in zip(full, most, strict=True)]
    for i, g in enumerate(pair):
        if tips[i] <= max(g.d_b, roots[i]):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: nothing is left of the teeth of gear {i + 1}.",
                hint="Take a smaller clearance or other profile shifts.",
            )
    out = {
        "tip_diameter_1": tips[0],
        "tip_diameter_2": tips[1],
        "shortening_1": (full[0] - tips[0]) / (2.0 * module),
        "shortening_2": (full[1] - tips[1]) / (2.0 * module),
        "full_tip_1": full[0],
        "full_tip_2": full[1],
        "clearance_before_1": distance - (full[0] + roots[1]) / 2.0,
        "clearance_before_2": distance - (full[1] + roots[0]) / 2.0,
        "clearance_after_1": distance - (tips[0] + roots[1]) / 2.0,
        "clearance_after_2": distance - (tips[1] + roots[0]) / 2.0,
        "centre_distance_result": distance,
        "shift_loss": first.x + second.x - (distance - (first.d + second.d) / 2.0) / module,
    }
    line = math.sqrt(distance**2 - base**2)
    pitch = math.pi * first.d_b / first.z

    def contact(ends) -> float:
        reach = [min(line, math.sqrt(t**2 - g.d_b**2) / 2.0) for t, g in zip(ends, pair, strict=True)]
        return (sum(reach) - line) / pitch

    out.update(contact_ratio_before=contact(full), contact_ratio_after=contact(tips))
    thin = []
    for i, g in enumerate(pair, 1):
        thickness = g.thickness(tips[i - 1]) * math.cos(g.helix_at(tips[i - 1]))
        out[f"tip_thickness_{i}"] = thickness
        if thickness < 0.2 * module:
            thin.append(str(i))
    if thin:
        ctx.warn("thin_tip", f"The tips of gear {' and '.join(thin)} are thinner than 0.2·m_n and can break off.")
    if out["contact_ratio_after"] < 1.1:
        ctx.warn("low_contact_ratio", "The transverse contact ratio is below 1.1.")
    if min(out["clearance_before_1"], out["clearance_before_2"]) < 0.0:
        ctx.warn("tips_touch_root", "With full tips the teeth would touch the root of the mating gear.")
    if v["least_shortening"] is not None and max(out["shortening_1"], out["shortening_2"]) <= v["least_shortening"]:
        ctx.warn("may_be_left_out", "The shortening is below the value you can accept; full tips will do.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tip shortening of a gear pair to keep the tip clearance",
        version="1.0.0",
        summary="Tip diameters of a profile-shifted gear pair that keep the tip clearance to the root of the mating gear, with clearance, "
        "contact ratio and tip thickness before and after.",
        keywords=(
            "tip shortening",
            "addendum shortening",
            "tip clearance gear",
            "topping gear",
            "profile shift tip diameter",
            "tip relief clearance k factor",
            "齿顶高修正",
            "齿顶高变动系数",
            "削顶",
            "顶隙",
            "变位齿轮齿顶圆",
        ),
        inputs=(
            *PAIR,
            optional(
                "centre_distance", "Centre distance. Leave out to mesh the two gears without backlash.", "mm", "a"
            ),
            ADDENDUM,
            Param(
                "dedendum_coefficient",
                "Dedendum of the basic rack over the module, to the root circle.",
                symbol="h_f*",
                default=1.25,
                default_reason="standard basic rack of ISO 53",
                hard_min=0.5,
                hard_max=2.5,
            ),
            Param(
                "clearance_coefficient",
                "Wanted tip clearance over the module.",
                symbol="c*",
                default=0.25,
                default_reason="standard basic rack of ISO 53",
                hard_min=0.05,
                hard_max=0.8,
            ),
            optional("least_shortening", "Shortening over the module that may be left out.", None, "k_0"),
        ),
        outputs=(
            Output("tip_diameter_1", "Tip diameter of the pinion.", "mm", "d_a1"),
            Output("tip_diameter_2", "Tip diameter of the gear.", "mm", "d_a2"),
            Output("shortening_1", "Shortening of the pinion teeth over the module.", "1", "k_1"),
            Output("shortening_2", "Shortening of the gear teeth over the module.", "1", "k_2"),
            Output("full_tip_1", "Tip diameter of the pinion without shortening.", "mm", "d_a1,0"),
            Output("full_tip_2", "Tip diameter of the gear without shortening.", "mm", "d_a2,0"),
            Output("clearance_before_1", "Clearance at the tip of the pinion with full teeth.", "mm", "c_1,0"),
            Output("clearance_before_2", "Clearance at the tip of the gear with full teeth.", "mm", "c_2,0"),
            Output("clearance_after_1", "Clearance at the tip of the pinion.", "mm", "c_1"),
            Output("clearance_after_2", "Clearance at the tip of the gear.", "mm", "c_2"),
            Output("contact_ratio_before", "Transverse contact ratio with full teeth.", "1", "ε_α0"),
            Output("contact_ratio_after", "Transverse contact ratio with shortened teeth.", "1", "ε_α"),
            Output("tip_thickness_1", "Normal tooth thickness at the tip of the pinion.", "mm", "s_an1"),
            Output("tip_thickness_2", "Normal tooth thickness at the tip of the gear.", "mm", "s_an2"),
            Output("centre_distance_result", "Centre distance that was used.", "mm", "a_u"),
            Output("shift_loss", "Sum of the profile shifts minus centre distance modification.", "1", "k"),
        ),
        formulas=(
            "d_a,0 = d + 2·m_n·(h_a* + x), d_f = d − 2·m_n·(h_f* − x), d = z·m_n/cos β",
            "d_a1 = min[d_a1,0; 2·(a − c*·m_n) − d_f2], d_a2 = min[d_a2,0; 2·(a − c*·m_n) − d_f1]",
            "k_1 = (d_a1,0 − d_a1)/(2·m_n), c_1 = a − (d_a1 + d_f2)/2",
            "k = x_1 + x_2 − [a − (d_1 + d_2)/2]/m_n",
            "ε_α = [√(d_a1² − d_b1²)/2 + √(d_a2² − d_b2²)/2 − a·sin α_wt]/p_bt",
            "a·cos α_wt = (d_b1 + d_b2)/2, inv α_wt = inv α_t + 2·(x_1 + x_2)·tan α_n/(z_1 + z_2)",
        ),
        assumptions=(
            "External spur or helical gears. The root circles are those of a rack-shaped cutter without backlash allowance.",
            "The profile shift counts as the generating shift.",
        ),
        limitations=(
            "Gears cut with a pinion-shaped cutter have other root circles; correct h_f* for them.",
            "The deeper cut that gives backlash enlarges the clearance a little; this is on the safe side.",
            "For an internal gear use mechanical/M-4004.",
        ),
        sources=(CLEARANCE, INVOLUTE, ISO_53),
        related=("mechanical/M-4005", "mechanical/M-4003", "mechanical/M-4007"),
        formula=_formula,
    )
)
