"""mechanical/R-2507 — Tension in the main bars with the shift for shear (EN 1992-1-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._abroad import (
    BAR_STRENGTH,
    LINK_ANGLE,
    SCOPE_EN,
    check_range,
    en1992,
)

CALC_ID = "mechanical/R-2507"


def _formula(v, ctx):
    d, force, moment = v["effective_depth"], v["shear"] * 1e3, v["moment"] * 1e6
    arm = v["lever_arm"] if v["lever_arm"] is not None else 0.9 * d
    if arm >= d:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: lever_arm must be below effective_depth.", hint="Leave it out to use 0.9·d."
        )
    check_range("en1992", 30.0, v["yield_strength"], CALC_ID)
    if v["links"] == "without":
        shift = d
    else:
        slope = math.radians(v["link_angle"])
        lean = 0.0 if v["link_angle"] == 90.0 else 1.0 / math.tan(slope)
        shift = arm * (v["cot_theta"] - lean) / 2.0
    extra = force * shift / arm
    pull = moment / arm + extra
    if v["largest_moment"] is not None:
        most = v["largest_moment"] * 1e6
        if most < moment:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: largest_moment must be at least moment.",
                hint="It is the largest moment of the same sign along this part of the beam.",
            )
        if pull > most / arm:
            pull = most / arm
            ctx.warn(
                "largest_moment_governs",
                "The force is not above that at the section with the largest moment, so the shift ends there.",
            )
    pull += v["axial_tension"] * 1e3
    if pull <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: there is no tension at this section.",
            hint="Give a moment, a shear force or an axial tension.",
        )
    needed = pull / (v["yield_strength"] / 1.15)
    result = {
        "tie_force": pull / 1e3,
        "shift": shift,
        "extra_force": extra / 1e3,
        "moment_force": moment / arm / 1e3,
        "steel": needed,
    }
    if v["span_steel"] is not None:
        result["support_steel"] = max(needed, 0.25 * v["span_steel"])
        if 0.25 * v["span_steel"] > needed:
            ctx.warn("quarter_of_span", "A quarter of the span steel is more than the force needs at an end support.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Tension in the main bars with the shift for shear (EN 1992-1-1)",
        version="1.0.0",
        summary="Force and steel that the main bars of a beam need at a section, with the extra tension from shear, for ending bars and for the end support, to EN 1992-1-1, 9.2.1.3 and 9.2.1.4.",
        keywords=(
            "curtailment",
            "shift rule",
            "tension shift",
            "bar cut-off",
            "end support anchorage",
            "additional tensile force",
            "EN 1992",
            "Eurocode 2",
            "钢筋截断",
            "拉力平移",
            "支座锚固力",
        ),
        inputs=(
            zero(
                "moment",
                "Design moment at this section, 0 at an end support that is free to turn.",
                "kN*m",
                "M_Ed",
                "an end support",
            ),
            zero("shear", "Design shear force at this section.", "kN", "V_Ed", "no shear force"),
            positive("effective_depth", "Depth from the compressed edge to the centre of the tension bars.", "mm", "d"),
            positive(
                "lever_arm",
                "Lever arm between the compressed concrete and the tension bars. Without it, 0.9·d counts.",
                "mm",
                "z",
                False,
            ),
            BAR_STRENGTH,
            Param(
                "links",
                "with: the shear force is carried by links. without: a slab or beam that needs no links.",
                kind="choice",
                choices=("with", "without"),
                default="with",
                default_reason="a beam with links",
            ),
            Param(
                "cot_theta",
                "Slope of the struts that was used for the links.",
                unit="1",
                symbol="cot θ",
                default=2.5,
                default_reason="the flattest strut, which gives the largest shift",
                hard_min=1.0,
                hard_max=2.5,
            ),
            LINK_ANGLE,
            positive(
                "largest_moment",
                "Largest moment in this part of the beam. It limits the force.",
                "kN*m",
                "M_max",
                False,
            ),
            zero("axial_tension", "Axial tension in the beam that these bars carry.", "kN", "N_Ed", "no axial force"),
            positive("span_steel", "Steel in the span, for the check of an end support.", "mm**2", "A_span", False),
        ),
        outputs=(
            Output("steel", "Steel for the tension at this section.", "mm**2", "A_s"),
            Output("tie_force", "Tension in the main bars.", "kN", "F_s"),
            Output(
                "shift", "Distance by which the line of the moments moves away from the largest moment.", "mm", "a_l"
            ),
            Output("extra_force", "Extra tension from shear.", "kN", "ΔF_td"),
            Output("moment_force", "Tension from the moment alone.", "kN", "F_M"),
            Output(
                "support_steel",
                "Steel that must go on to the end support, at least a quarter of the span steel.",
                "mm**2",
                "A_sup",
            ),
        ),
        formulas=(
            "F_s = min(M_Ed/z + ΔF_td, M_max/z) + N_Ed",
            "ΔF_td = V_Ed·a_l/z, F_M = M_Ed/z",
            "with links: a_l = z·(cot θ − cot α)/2",
            "without links: a_l = d",
            "A_s = F_s/f_yd, f_yd = f_yk/1.15",
            "A_sup = max(A_s, 0.25·A_span)",
        ),
        assumptions=(
            "The main bars and the sloping struts form a truss, so the bars feel the moment of a section farther in.",
            "z = 0.9·d if no lever arm is given.",
        ),
        limitations=(
            SCOPE_EN,
            "A bar that is no longer needed goes on by its anchorage length beyond the point that follows from this force, see mechanical/R-6401.",
            "At an end support the anchorage length counts from the face of the support.",
            "Bottom bars at a support between two spans must go at least 10 bar diameters into the support.",
        ),
        sources=(
            en1992("9.2.1.3", "Ending of tension bars and the shift."),
            en1992("9.2.1.4", "End supports."),
            en1992("6.2.3 (7)", "Extra tension from shear."),
        ),
        related=(
            "mechanical/R-2502",
            "mechanical/R-6401",
            "mechanical/R-2501",
        ),
        formula=_formula,
    )
)
