"""mechanical/R-7103 — Shear strength of a prestressed beam (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._beam import (
    CONCRETE_GRADE,
    LOAD_KIND,
    STEEL,
    STIRRUP_STEEL,
    crushing,
    shear_share,
    stirrup_strength,
    web_factor,
)
from ._prestress import (
    CONCRETE,
    SCOPE,
    gb50010,
    need_together,
)

CALC_ID = "mechanical/R-7103"


def _formula(v, ctx):
    b, h0 = v["width"], v["effective_depth"]
    web = h0 if v["web_height"] is None else v["web_height"]
    if web > h0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: web_height must not be above effective_depth.",
            hint="Leave it out for a rectangle.",
        )
    fc, ft = CONCRETE[v["concrete"]][:2]
    fyv = stirrup_strength(v["stirrup_steel"])
    share, ratio = shear_share(v["load_kind"], v["shear_span"], h0, CALC_ID)
    concrete = share * ft * b * h0
    if need_together(CALC_ID, "Both belong to the stirrups.", stirrup_area=v["stirrup_area"], spacing=v["spacing"]):
        steel = fyv * v["stirrup_area"] / v["spacing"] * h0
    else:
        steel = 0.0
    force = min(v["zero_force"] * 1e3, 0.3 * fc * v["section_area"])
    if v["zero_force"] * 1e3 > force * (1.0 + 1e-9):
        ctx.warn("prestress_capped", "The prestressing force counts only up to 0.3·f_c·A_0.")
    help_ = 0.05 * force if v["prestress_helps"] == "yes" else 0.0
    bent = 0.0
    for area, angle, strength in (
        ("bent_bar_area", "bent_bar_angle", STEEL[v["steel"]][1]),
        ("draped_area", "draped_angle", v["design_strength"]),
    ):
        if v[area] > 0.0:
            if v[angle] is None or strength is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: {area} needs its angle and its strength.",
                    hint=f"Enter {angle}, and design_strength for tendons.",
                )
            bent += 0.8 * strength * v[area] * math.sin(math.radians(v[angle]))
    strength = concrete + steel + help_ + bent
    limit = web_factor(web / b) * crushing(v["concrete"]) * fc * b * h0
    result = {
        "shear_strength": min(strength, limit) / 1e3,
        "concrete_share": concrete / 1e3,
        "stirrup_share": steel / 1e3,
        "prestress_share": help_ / 1e3,
        "bent_share": bent / 1e3,
        "section_limit": limit / 1e3,
        "free_strength": (concrete + help_) / 1e3,
    }
    if ratio:
        result["span_ratio"] = ratio
    if v["shear"] is not None:
        load = v["shear"] * 1e3
        result["utilization"] = 100.0 * load / min(strength, limit)
        result["needed_stirrups"] = max(load - concrete - help_ - bent, 0.0) / (fyv * h0) * 1e3
        if load > limit * (1.0 + 1e-9):
            ctx.warn(
                "section_too_small",
                "The shear force is above the limit of the section, so the web would crush. Stirrups do not help.",
            )
        elif load > strength * (1.0 + 1e-9):
            ctx.warn("overloaded", "The shear force is above the strength. Use more stirrups.")
        if load > concrete + help_ and (v["stirrup_area"] or 0.0) / (b * (v["spacing"] or 1.0)) < 0.24 * ft / fyv * (
            1.0 - 1e-9
        ):
            ctx.warn("few_stirrups", "The stirrup ratio is below 0.24·f_t/f_yv (9.2.9).")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Shear strength of a prestressed beam (GB/T 50010)",
        version="1.0.0",
        summary="Shear strength of a prestressed beam from concrete, stirrups, the prestress, bent-up bars and draped tendons, with the limit of the section, to GB/T 50010, 6.3.1, 6.3.4 and 6.3.5.",
        keywords=(
            "prestressed beam",
            "shear strength",
            "stirrups",
            "draped tendon",
            "web crushing",
            "GB/T 50010",
            "预应力混凝土梁",
            "斜截面受剪承载力",
            "箍筋",
            "弯起预应力筋",
            "截面限制条件",
        ),
        inputs=(
            positive(
                "shear",
                "Design shear force, with the secondary shear of a continuous beam (mechanical/R-7111).",
                "kN",
                "V",
                False,
            ),
            positive("width", "Width of the section, or of its web.", "mm", "b"),
            positive(
                "effective_depth",
                "Distance from the pressed edge to the centre of the pull in all bottom steel.",
                "mm",
                "h_0",
            ),
            positive(
                "web_height",
                "Clear height of the web for a T- or I-section (6.3.1). Left out: a rectangle, h_0.",
                "mm",
                "h_w",
                False,
            ),
            CONCRETE_GRADE,
            *LOAD_KIND,
            STIRRUP_STEEL,
            positive("stirrup_area", "Area of all legs of one stirrup.", "mm**2", "A_sv", False),
            positive("spacing", "Spacing of the stirrups.", "mm", "s", False),
            not_negative(
                "zero_force",
                "Prestressing force when the concrete has no stress, after all losses, without the draped tendons (10.1.13).",
                "kN",
                "N_p0",
            ),
            positive("section_area", "Area of the transformed section.", "mm**2", "A_0"),
            Param(
                "prestress_helps",
                "no for continuous beams, for simple beams that may crack, and if the prestress bends the beam the same way as the load.",
                kind="choice",
                choices=("no", "yes"),
                default="yes",
                default_reason="a simple beam without cracks",
            ),
            zero("bent_bar_area", "Area of bent-up bars in one plane.", "mm**2", "A_sb", "no bent-up bars"),
            not_negative("bent_bar_angle", "Angle between these bars and the beam.", "deg", "α_s", False),
            Param(
                "steel",
                "Grade of the bent-up bars.",
                kind="choice",
                choices=tuple(STEEL),
                default="HRB400",
                default_reason="the usual bars",
            ),
            zero("draped_area", "Area of draped tendons in one plane.", "mm**2", "A_pb", "no draped tendons"),
            not_negative(
                "draped_angle", "Angle between these tendons and the beam at the sloping crack.", "deg", "α_p", False
            ),
            positive(
                "design_strength",
                "Design strength of the draped tendons. 1320 MPa for strands of 1860 MPa.",
                "MPa",
                "f_py",
                False,
            ),
        ),
        outputs=(
            Output("shear_strength", "Shear strength, not above the limit of the section.", "kN", "V_u"),
            Output("concrete_share", "Part of the concrete.", "kN", "V_c"),
            Output("stirrup_share", "Part of the stirrups.", "kN", "V_s"),
            Output("prestress_share", "Part of the prestress.", "kN", "V_p"),
            Output("bent_share", "Part of bent-up bars and draped tendons.", "kN", "V_b"),
            Output("section_limit", "Limit of the section.", "kN", "V_max"),
            Output(
                "free_strength",
                "Shear force up to which stirrups follow only from the rules for detailing (6.3.7).",
                "kN",
                "V_0",
            ),
            Output("span_ratio", "Shear span ratio that counts.", "1", "λ"),
            Output("needed_stirrups", "Needed area of all stirrup legs per metre of beam.", "mm**2/m", "a_sv"),
            Output("utilization", "Shear force over the strength.", "percent", "η"),
        ),
        formulas=(
            "V_u = min(V_c + V_s + V_p + V_b, V_max)",
            "V_c = α_cv·f_t·b·h_0, α_cv = 0.7, or 1.75/(λ + 1) for point loads, λ = a/h_0 between 1.5 and 3",
            "V_s = f_yv·A_sv/s·h_0, f_yv ≤ 360 MPa",
            "V_p = 0.05·min(N_p0, 0.3·f_c·A_0), or 0 if the prestress does not help",
            "V_b = 0.8·f_y·A_sb·sin α_s + 0.8·f_py·A_pb·sin α_p",
            "V_max = k·β_c·f_c·b·h_0, k = 0.25 for h_w/b ≤ 4, 0.20 for h_w/b ≥ 6, on a line between",
            "V_0 = V_c + V_p",
            "a_sv = (V − V_c − V_p − V_b)/(f_yv·h_0), η = V/V_u",
        ),
        assumptions=("The sloping crack crosses the stirrups over the length h_0, and all of them yield.",),
        limitations=(
            SCOPE,
            "In pretensioned beams the prestress near the end is smaller. Work out N_p0 with the stress of mechanical/R-7110.",
            "Check the sections at the support, where the web gets thinner, and where stirrups or bent bars change (6.3.2).",
        ),
        sources=(
            gb50010("6.3.1", "Limit of the section."),
            gb50010("6.3.4, 6.3.5", "Shear strength with prestress, bent-up bars and tendons."),
            gb50010("6.3.7, 9.2.9", "Stirrups from the rules for detailing."),
        ),
        related=(
            "mechanical/R-7201",
            "mechanical/R-7110",
            "mechanical/R-7111",
            "mechanical/R-2102",
        ),
        formula=_formula,
    )
)
