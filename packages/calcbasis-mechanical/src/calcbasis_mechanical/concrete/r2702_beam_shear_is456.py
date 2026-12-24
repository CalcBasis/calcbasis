"""mechanical/R-2702 — Shear strength and links of a beam (IS 456)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._abroad import (
    CUBE_STRENGTH,
    SCOPE_IS,
    check_range,
    is456,
    is_shear,
    is_shear_limit,
    sp16,
)

CALC_ID = "mechanical/R-2702"


def _formula(v, ctx):
    f, b, d = v["concrete_strength"], v["width"], v["effective_depth"]
    check_range("is456", f, None, CALC_ID)
    ratio = 100.0 * v["steel_area"] / (b * d)
    force = v["shear"] * 1e3
    if v["moment"] > 0.0 and v["taper_angle"] != 0.0:
        force = max(force - v["moment"] * 1e6 * math.tan(math.radians(v["taper_angle"])) / d, 0.0)
    boost = 1.0
    if v["axial_force"] > 0.0:
        if v["gross_area"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: axial_force needs gross_area.",
                hint="Give the area of the whole concrete section.",
            )
        boost = min(1.0 + 3.0 * v["axial_force"] * 1e3 / (v["gross_area"] * f), 1.5)
    stress, own, top = force / (b * d), boost * is_shear(f, ratio), is_shear_limit(f)
    design = 0.87 * min(v["link_strength"], 415.0)
    angle = math.radians(v["link_angle"])
    lean = math.sin(angle) + math.cos(angle)
    rest = max(force - own * b * d, 0.0)
    bent = 0.0
    if v["bent_area"] > 0.0:
        bent = 0.87 * min(v["bent_strength"], 415.0) * v["bent_area"] * math.sin(math.radians(v["bent_angle"]))
    least = 0.4 * b / design
    needed = (rest - min(bent, rest / 2.0)) / (design * d * lean)
    minor = stress < own / 2.0
    if stress > own:
        needed = max(needed, least)
    elif not minor:
        needed = least
    result = {
        "shear_stress": stress,
        "concrete_stress": own,
        "stress_limit": top,
        "concrete_shear": own * b * d / 1e3,
        "steel_ratio": ratio,
        "needed_links": 1e3 * needed,
        "minimum_links": 1e3 * least,
        "largest_spacing": min(300.0, (1.0 if v["link_angle"] <= 45.0 * (1.0 + 1e-9) else 0.75) * d),
    }
    if stress > top * (1.0 + 1e-9):
        ctx.warn(
            "section_too_small",
            "The shear stress is above the largest one, whatever the links. Use a larger section or stronger concrete.",
        )
    if minor:
        ctx.warn(
            "links_may_be_left_out",
            "The shear stress is below half of the strength of the concrete. A member of small importance, such as a lintel, needs no links.",
        )
    legs, spacing = v["link_area"], v["link_spacing"]
    if (legs is None) != (spacing is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: your links need link_area and link_spacing.",
            hint="Give both, or leave both out.",
        )
    if legs is not None:
        by_links = design * legs * d * lean / spacing
        by_bent = min(bent, by_links)
        strength = min(own * b * d + by_links + by_bent, top * b * d)
        result.update(
            {
                "link_shear": by_links / 1e3,
                "bent_shear": by_bent / 1e3,
                "shear_strength": strength / 1e3,
                "utilization": 100.0 * force / strength,
            }
        )
        if force > strength * (1.0 + 1e-9):
            ctx.warn("too_weak", "The shear force is above the strength of the beam.")
        if legs / spacing < least * (1.0 - 1e-9):
            ctx.warn("links_below_minimum", "The links are below the smallest amount.")
        if spacing > result["largest_spacing"] * (1.0 + 1e-9):
            ctx.warn("links_too_far_apart", "The links are farther apart than the code allows.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Shear strength and links of a beam (IS 456)",
        version="1.0.0",
        summary="Shear strength of a beam with links and bent-up bars, the links that it needs and their largest spacing, to IS 456:2000, clause 40.",
        keywords=(
            "shear",
            "stirrups",
            "links",
            "bent-up bars",
            "shear reinforcement",
            "minimum shear reinforcement",
            "IS 456",
            "varying depth",
            "印度规范",
            "梁受剪",
            "箍筋",
            "弯起钢筋",
        ),
        inputs=(
            positive("shear", "Design shear force.", "kN", "V_u"),
            positive("width", "Width of the web.", "mm", "b"),
            positive("effective_depth", "Effective depth of the beam.", "mm", "d"),
            positive(
                "steel_area",
                "Tension bars that go on at least one effective depth beyond the section, or that are fully anchored at a support.",
                "mm**2",
                "A_st",
            ),
            CUBE_STRENGTH,
            Param(
                "link_strength",
                "Characteristic yield strength of the links. At most 415 MPa counts.",
                unit="MPa",
                symbol="f_yv",
                default=415.0,
                default_reason="Fe 415, the most that counts",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "link_angle",
                "Angle between the links and the axis of the beam, 90 for vertical links.",
                unit="deg",
                symbol="α",
                default=90.0,
                default_reason="vertical links",
                hard_min=45.0,
                hard_max=90.0,
            ),
            positive("link_area", "Area of all legs of one link, to check your links.", "mm**2", "A_sv", False),
            positive("link_spacing", "Spacing of the links along the beam.", "mm", "s_v", False),
            zero(
                "bent_area", "Area of bars that are bent up together at one place.", "mm**2", "A_b", "no bent-up bars"
            ),
            Param(
                "bent_angle",
                "Angle between the bent-up bars and the axis of the beam.",
                unit="deg",
                symbol="α_b",
                default=45.0,
                default_reason="the usual angle",
                hard_min=45.0,
                hard_max=90.0,
            ),
            Param(
                "bent_strength",
                "Characteristic yield strength of the bent-up bars. At most 415 MPa counts.",
                unit="MPa",
                symbol="f_yb",
                default=415.0,
                default_reason="Fe 415, the most that counts",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            zero(
                "moment",
                "Design moment at the section, for a beam with varying depth.",
                "kN*m",
                "M_u",
                "a beam of even depth",
            ),
            Param(
                "taper_angle",
                "Angle between the top and bottom edges. Positive if the depth grows in the direction in which the moment grows, else negative.",
                unit="deg",
                symbol="β",
                default=0.0,
                default_reason="a beam of even depth",
                hard_min=-30.0,
                hard_max=30.0,
            ),
            zero("axial_force", "Design axial force in compression.", "kN", "P_u", "no axial force"),
            positive("gross_area", "Area of the whole concrete section, for the axial force.", "mm**2", "A_g", False),
        ),
        outputs=(
            Output("shear_strength", "Shear strength with your links.", "kN", "V_R"),
            Output("utilization", "Shear force over strength.", "percent", "η"),
            Output("shear_stress", "Shear stress.", "MPa", "τ_v"),
            Output("concrete_stress", "Shear strength of the concrete.", "MPa", "τ_c"),
            Output("stress_limit", "Largest shear stress with any links.", "MPa", "τ_max"),
            Output("concrete_shear", "Shear force that the concrete takes.", "kN", "V_c"),
            Output("link_shear", "Shear force that your links take.", "kN", "V_s"),
            Output("bent_shear", "Shear force of the bent-up bars that counts.", "kN", "V_b"),
            Output("needed_links", "Area of link legs that you need on each metre of beam.", "mm**2/m", "a_req"),
            Output("minimum_links", "Smallest area of link legs.", "mm**2/m", "a_min"),
            Output("largest_spacing", "Largest spacing of the links.", "mm", "s_max"),
            Output("steel_ratio", "Tension steel over the web section.", "percent", "p_t"),
        ),
        formulas=(
            "τ_v = V/(b·d), V = V_u − M_u·tan β/d",
            "τ_c = δ·0.85·√(0.8·f_ck)·(√(1 + 5·β_c) − 1)/(6·β_c), β_c = max[0.8·f_ck/(6.89·p_t), 1], f_ck ≤ 40 MPa",
            "p_t = 100·A_st/(b·d), from 0.15 to 3 in τ_c",
            "δ = min[1 + 3·P_u/(A_g·f_ck), 1.5]",
            "V_c = τ_c·b·d, V_s = 0.87·f_yv·A_sv·d·(sin α + cos α)/s_v",
            "V_b = min(0.87·f_yb·A_b·sin α_b, V_s), as bent bars may carry at most half",
            "V_R = min(V_c + V_s + V_b, τ_max·b·d), η = V/V_R",
            "a_req = (V − V_c − V_b)/[0.87·f_yv·d·(sin α + cos α)], at least a_min for τ_v ≥ τ_c/2, with V_b ≤ (V − V_c)/2",
            "a_min = 0.4·b/(0.87·f_yv), f_yv and f_yb ≤ 415 MPa",
            "s_max = min(0.75·d, 300 mm); min(d, 300 mm) for links at 45°",
        ),
        assumptions=("The links go around the outer tension and compression bars.",),
        limitations=(
            SCOPE_IS,
            "The strength of the concrete uses the formula of SP 16 behind Table 19. It differs from the rounded table by about 0.01 MPa.",
            "The largest stress is the one of Table 20 for the next grade below yours.",
            "The extra strength near a support (40.5) and of thin slabs (40.2.1.1) is not counted.",
            "Links between 45 and 90 degrees use the spacing of vertical links, on the safe side.",
            "For torsion see mechanical/R-2703. For beams in earthquakes see mechanical/R-2807.",
        ),
        sources=(
            is456("40.1 to 40.4", "Shear stress, strength of the concrete and links."),
            is456("26.5.1.5, 26.5.1.6", "Spacing and smallest amount of links."),
            sp16("4.1", "Formula behind the table of the shear strength."),
        ),
        related=(
            "mechanical/R-2703",
            "mechanical/R-2807",
            "mechanical/R-2701",
            "mechanical/R-2501",
        ),
        formula=_formula,
    )
)
