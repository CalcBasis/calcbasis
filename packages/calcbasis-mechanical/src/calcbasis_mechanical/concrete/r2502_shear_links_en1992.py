"""mechanical/R-2502 — Shear links of a beam with a variable strut angle (EN 1992-1-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._abroad import (
    ALPHA_CC,
    CYLINDER,
    LINK_ANGLE,
    SAFETY,
    SCOPE_EN,
    check_range,
    en1992,
    en_cot,
    en_softening,
)

CALC_ID = "mechanical/R-2502"


def _formula(v, ctx):
    f, fy, b, d, force = v["concrete_strength"], v["yield_strength"], v["width"], v["effective_depth"], v["shear"] * 1e3
    check_range("en1992", f, fy, CALC_ID)
    arm = v["lever_arm"] if v["lever_arm"] is not None else 0.9 * d
    if arm >= d:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: lever_arm must be below effective_depth.", hint="Leave it out to use 0.9·d."
        )
    slope = math.radians(v["link_angle"])
    sine, lean = math.sin(slope), 0.0 if v["link_angle"] == 90.0 else 1.0 / math.tan(slope)
    design = v["long_term_factor"] * f / v["concrete_factor"]
    steel = fy / 1.15
    squeeze = v["axial_stress"] / design
    if squeeze >= 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the mean compression is not below the strength of the concrete.",
            hint="axial_stress is the axial force over the area of the section.",
        )
    state = 1.0 + squeeze if squeeze <= 0.25 else 1.25 if squeeze <= 0.5 else 2.5 * (1.0 - squeeze)
    full = state * b * arm * en_softening(f) * design

    def crush(cot):
        return full * (cot + lean) / (1.0 + cot**2)

    cot = v["cot_theta"]
    if cot is None:
        cot = en_cot(force / full, lean)
    if cot is None or force > crush(cot) * (1.0 + 1e-9):
        most = crush(1.0 if cot is None else cot) / 1e3
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the struts in the web would crush. They carry at most {most:.4g} kN here.",
            hint="Make the web wider or deeper, use stronger concrete, or let a given cot_theta come closer to 1.",
        )
    least = 0.08 * math.sqrt(f) / fy * b * sine
    by_shear = force / (arm * steel * (cot + lean) * sine)
    if by_shear < least:
        ctx.warn("minimum_links_govern", "The smallest links decide, not the shear force.")
    result = {
        "links": max(by_shear, least) * 1e3,
        "links_by_shear": by_shear * 1e3,
        "minimum_links": least * 1e3,
        "cot_used": cot,
        "strut_angle": math.degrees(math.atan(1.0 / cot)),
        "strut_capacity": crush(cot) / 1e3,
        "largest_shear": crush(1.0) / 1e3,
        "strut_utilization": 100.0 * force / crush(cot),
        "largest_spacing": 0.75 * d * (1.0 + lean),
        "extra_tension": 0.5 * force * (cot - lean) / 1e3,
        "chord_factor": state,
    }
    area, spacing = v["link_area"], v["link_spacing"]
    if (area is None) != (spacing is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a check of chosen links needs link_area and link_spacing.",
            hint="link_area counts all legs of one link.",
        )
    if area is not None:
        per = area / spacing
        best = v["cot_theta"]
        if best is None:
            best = min(max(math.sqrt(max(full / (arm * per * steel * sine) - 1.0, 0.0)), 1.0), 2.5)
        capacity = min(arm * per * steel * (best + lean) * sine, crush(best))
        result.update({"capacity": capacity / 1e3, "utilization": 100.0 * force / capacity})
        if force > capacity * (1.0 + 1e-9):
            ctx.warn(
                "too_weak", "The chosen links do not carry the shear force. Use thicker links or a smaller spacing."
            )
        if per < least * (1.0 - 1e-9):
            ctx.warn("links_below_minimum", "The chosen links are below the smallest amount of 9.2.2.")
        if spacing > 0.75 * d * (1.0 + lean) * (1.0 + 1e-9):
            ctx.warn("links_too_far_apart", "The spacing of the chosen links is above the largest one of 9.2.2.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Shear links of a beam with a variable strut angle (EN 1992-1-1)",
        version="1.0.0",
        summary="Links of a concrete beam in shear by the truss with a variable angle, with the check of the struts and the extra tension in the main bars, to EN 1992-1-1, 6.2.3.",
        keywords=(
            "shear reinforcement",
            "stirrups",
            "links",
            "variable strut inclination",
            "truss model",
            "crushing of the struts",
            "cot theta",
            "EN 1992",
            "Eurocode 2",
            "欧标受剪",
            "变角桁架",
            "箍筋计算",
        ),
        inputs=(
            positive(
                "shear",
                "Design shear force. For a load spread on top, the force at the distance d from the support is enough for the links.",
                "kN",
                "V_Ed",
            ),
            positive(
                "width", "Smallest width of the web between the tension bars and the compressed edge.", "mm", "b_w"
            ),
            positive("effective_depth", "Depth from the compressed edge to the centre of the tension bars.", "mm", "d"),
            positive(
                "lever_arm",
                "Lever arm between the compressed concrete and the tension bars. Without it, 0.9·d counts.",
                "mm",
                "z",
                False,
            ),
            CYLINDER,
            Param(
                "yield_strength",
                "Characteristic yield strength of the links.",
                unit="MPa",
                symbol="f_ywk",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            LINK_ANGLE,
            Param(
                "cot_theta",
                "Slope of the struts, from 1.0 for 45 degrees to 2.5 for 21.8 degrees. Without it, the flattest strut that does not crush counts, which gives the fewest links.",
                unit="1",
                symbol="cot θ",
                required=False,
                hard_min=1.0,
                hard_max=2.5,
            ),
            zero(
                "axial_stress",
                "Mean compression in the section from an axial force or prestress.",
                "MPa",
                "σ_cp",
                "no axial force",
            ),
            positive("link_area", "Area of all legs of one link, to check chosen links.", "mm**2", "A_sw", False),
            positive("link_spacing", "Spacing of these links along the beam.", "mm", "s", False),
            ALPHA_CC,
            SAFETY,
        ),
        outputs=(
            Output("links", "Links to provide, all legs, per metre of beam.", "mm**2/m", "a_sw"),
            Output("links_by_shear", "Links for the shear force alone.", "mm**2/m", "a_V"),
            Output("minimum_links", "Smallest links.", "mm**2/m", "a_min"),
            Output("cot_used", "Slope of the struts for these links.", "1", "c"),
            Output("strut_angle", "Angle between the struts and the axis.", "deg", "θ"),
            Output("strut_capacity", "Shear force at which the struts crush, at this slope.", "kN", "V_max"),
            Output(
                "largest_shear",
                "Shear force at which the struts crush at 45 degrees. No links can carry more.",
                "kN",
                "V_45",
            ),
            Output("strut_utilization", "Shear force over the capacity of the struts.", "percent", "η_c"),
            Output("largest_spacing", "Largest spacing of the links along the beam.", "mm", "s_max"),
            Output("extra_tension", "Extra tension that the shear force adds in the main bars.", "kN", "ΔF_td"),
            Output("chord_factor", "Factor for the axial compression.", "1", "α_cw"),
            Output("capacity", "Shear strength with the chosen links.", "kN", "V_Rd"),
            Output("utilization", "Shear force over the strength with the chosen links.", "percent", "η"),
        ),
        formulas=(
            "a_V = V_Ed/[z·f_ywd·(c + cot α)·sin α], f_ywd = f_ywk/1.15",
            "V_max = α_cw·b_w·z·ν·f_cd·(c + cot α)/(1 + c²), f_cd = α_cc·f_ck/γ_c",
            "ν = 0.6·(1 − f_ck/250)",
            "c = cot θ, 1.0 ≤ c ≤ 2.5; if not given, the largest c with V_max ≥ V_Ed",
            "V_45 = V_max at c = 1, η_c = V_Ed/V_max",
            "α_cw = 1 + σ_cp/f_cd up to 0.25·f_cd, 1.25 up to 0.5·f_cd, 2.5·(1 − σ_cp/f_cd) above",
            "a_min = 0.08·√f_ck/f_ywk·b_w·sin α, a_sw = max(a_V, a_min)",
            "s_max = 0.75·d·(1 + cot α)",
            "ΔF_td = 0.5·V_Ed·(c − cot α)",
            "V_Rd = min[A_sw/s·z·f_ywd·(c + cot α)·sin α, V_max], η = V_Ed/V_Rd; if cot θ is not given, c = √(α_cw·b_w·ν·f_cd·s/(A_sw·f_ywd·sin α) − 1) within its limits",
        ),
        assumptions=(
            "The beam works as a truss: links in tension, sloping struts of concrete, and all shear goes to the links.",
            "z = 0.9·d if no lever arm is given. This is for sections without axial tension or large compression.",
        ),
        limitations=(
            SCOPE_EN,
            "A section that needs no links by 6.2.2 still needs the smallest ones in a beam. For slabs see mechanical/C-1407.",
            "Check the struts at the face of the support with the full force there, also where a load close to the support is reduced.",
            "Loads that hang on the lower side of the beam need more links.",
            "Ducts in the web make it thinner, see 6.2.3 (6). Give the reduced width.",
            "The flatter strut saves links but needs more tension in the main bars at the support, see mechanical/R-2507.",
        ),
        sources=(
            en1992("6.2.3", "Members that need shear reinforcement."),
            en1992("9.2.2", "Smallest links and largest spacing."),
        ),
        related=(
            "mechanical/R-2506",
            "mechanical/R-2507",
            "mechanical/R-2505",
            "mechanical/C-1407",
            "mechanical/R-2102",
        ),
        formula=_formula,
    )
)
