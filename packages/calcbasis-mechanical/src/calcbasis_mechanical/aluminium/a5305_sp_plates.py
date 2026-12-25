"""mechanical/A-5305 — webs, flanges and stiffeners to SP 128.13330."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import EPS, choice, load, need, outside, passes, positive
from ._sp128 import SP_NOTE, SP_YOUNG, STRENGTH, WORKING, relative, sp128

CALC_ID = "mechanical/A-5305"
FREE = {"welded_or_extruded": (75.0, 95.0), "bolted": (115.0, 123.0)}  # 7.5.3
WEBS = {"i_section": (52.0, 3.1), "h_section": (46.0, 3.5), "channel_or_box": (42.0, 2.5), "square_box": (37.0, 2.25)}
FLANGES = {"i_or_tee_flange": (14.0, 0.8), "channel_flange": (15.0, 0.8), "equal_angle_leg": (14.0, 0.7)}
CAPS = {"web": 5.3, "flange": 1.3}


def _member_limit(v, shape, table, cap):
    """Tables 21 and 22: from a relative member slenderness of 1 to one of 5, linear between."""
    lead, last = table[shape]
    first = lead / sqrt(SP_YOUNG / v["design_strength"] + 507.0)
    share = min(1.0, max(0.0, (need(v, "member_slenderness", "A part of a column") - 1.0) / 4.0))
    limit = first + (last - first) * share
    spare = 1.0
    if v["member_stress"] is not None:
        factor = need(v, "buckling_factor", "The higher limit for low stress")
        spare = min(1.5, max(1.0, sqrt(v["design_strength"] * factor / v["member_stress"])))
    return min(limit * spare, max(cap, limit)), spare


def _beam_web(v, ctx, slenderness, out):
    strength, ratio = v["design_strength"], v["design_strength"] / SP_YOUNG
    lead, slope = FREE[v["web_joint"]]
    limit = lead * (1.0 - slope * ratio) * sqrt(ratio)
    normal = need(v, "bending_stress", "The web of a beam")
    shear, shear_strength = need(v, "shear_stress", "The web of a beam"), need(v, "shear_strength", "The web of a beam")
    height, spacing = v["height"], v["stiffener_spacing"]
    small, inverse = height, 0.0
    if spacing is not None:
        small, inverse = min(height, spacing), (min(height, spacing) / max(height, spacing)) ** 2
        if spacing > 2.0 * height * (1.0 + EPS):
            ctx.warn("stiffeners_too_far", "Stiffeners may not be further apart than twice the height of the web.")
    elif slenderness > 2.5 * (1.0 + EPS):
        ctx.warn("stiffeners_needed", "A web with a relative slenderness above 2.5 needs transverse stiffeners.")
    critical = 30.0 * strength / slenderness**2
    critical_shear = 10.3 * (1.0 + 0.76 * inverse) * shear_strength / (small / v["thickness"]) ** 2 / ratio
    joint = sqrt(4.0 / 9.0 * normal**2 + 3.0 * shear**2)
    if joint > strength * (1.0 + EPS):
        raise outside(
            CALC_ID,
            f"the stress intensity in the web is {joint:.1f} MPa, above the design strength.",
            "Use a thicker web.",
        )
    theta = 1.0
    if joint > 0.7 * strength:
        theta = 1.0 - 11.0 * (joint / strength - 0.7) ** 2 / (1.0 + 507.0 * ratio)
    use = sqrt((normal / critical) ** 2 + (shear / critical_shear) ** 2) / (theta * v["working_factor"])
    out |= {
        "critical_stress": critical,
        "critical_shear": critical_shear,
        "plasticity_factor": theta,
        "check_needed": 0.0 if slenderness <= limit * (1.0 + EPS) else 1.0,
        "utilization": use,
        "stiffener_width": height / 30.0 + 40.0,
        "stiffener_inertia": 3.0 * height * v["thickness"] ** 3,
    }
    out["stiffener_thickness"] = out["stiffener_width"] / 12.0
    if out["check_needed"]:
        passes(ctx, use, "The web")
    return limit


def _formula(v, ctx):
    slenderness = v["height"] / v["thickness"] * relative(v["design_strength"])
    out = {"plate_slenderness": slenderness}
    if v["part"] == "beam_web":
        out["slenderness_limit"] = _beam_web(v, ctx, slenderness, out)
        return out
    if v["part"] == "column_web":
        shape = need(v, "column_shape", "The web of a column")
        limit, spare = _member_limit(v, shape, WEBS, CAPS["web"])
    else:
        limit, spare = _member_limit(v, need(v, "flange_shape", "A flange"), FLANGES, CAPS["flange"])
    out |= {"slenderness_limit": limit, "spare_factor": spare, "utilization": slenderness / limit}
    out["least_thickness"] = v["height"] * relative(v["design_strength"]) / limit
    passes(ctx, out["utilization"], "The plate")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Webs, flanges and web stiffeners of aluminium members (Russian code SP 128)",
        version="1.0.0",
        summary=(
            "Buckling of the web of an aluminium beam with transverse stiffeners by SP 128.13330.2016, least size of the "
            "stiffeners, and the slenderness limits for the webs and flanges of columns."
        ),
        keywords=(
            "SP 128.13330 aluminium web buckling stiffeners",
            "Russian code aluminium flange outstand limit",
            "устойчивость стенки балки алюминий ребра жесткости",
            "свес полки предельная гибкость алюминий СП 128",
            "俄标 铝合金 腹板 稳定 加劲肋",
            "俄罗斯规范 铝结构 翼缘 宽厚比 限值",
        ),
        inputs=(
            choice("part", "Which plate is checked.", "beam_web", "column_web", "flange"),
            positive(
                "height",
                "Design height of the web (extruded: clear height between the flanges; welded: full height) or design width "
                "of the flange outstand.",
                "mm",
                "h",
            ),
            positive("thickness", "Thickness of the plate.", "mm", "t"),
            STRENGTH,
            WORKING,
            load("bending_stress", "Beam web: compressive bending stress at its edge.", "MPa", "σ", required=False),
            load("shear_stress", "Beam web: mean shear stress Q/(t·h).", "MPa", "τ", required=False),
            positive(
                "shear_strength", "Beam web: design shear strength R_s of the metal.", "MPa", "R_s", required=False
            ),
            positive(
                "stiffener_spacing",
                "Beam web: distance between transverse stiffeners. Leave it out for a web without stiffeners.",
                "mm",
                "a",
                required=False,
            ),
            choice(
                "web_joint",
                "Beam web: how the flanges are joined to it.",
                *FREE,
                default="welded_or_extruded",
                default_reason="The lower limit.",
            ),
            positive(
                "member_slenderness",
                "Column: relative slenderness of the member, λ·sqrt(R/E).",
                "1",
                "λ_r",
                required=False,
            ),
            choice(
                "column_shape",
                "Column web: section. For a rectangular box the wider side.",
                *WEBS,
                required=False,
            ),
            choice(
                "flange_shape",
                "Flange without a lip: i_or_tee_flange, channel_flange (also the wide leg of an unequal angle and the stem of "
                "a tee) or equal_angle_leg.",
                *FLANGES,
                required=False,
            ),
            positive(
                "member_stress", "Column: stress N/A, for a higher limit when it is low.", "MPa", "σ_N", required=False
            ),
            positive(
                "buckling_factor",
                "Column: the lowest buckling factor used in its check.",
                "1",
                "φ",
                hard_max=1.0,
                required=False,
            ),
        ),
        outputs=(
            Output("utilization", "Beam web: utilization for buckling. Column: slenderness over its limit.", "1", "U"),
            Output("plate_slenderness", "Relative slenderness of the plate.", "1", "λ_p", intermediate=True),
            Output(
                "slenderness_limit",
                "Beam web: value up to which no buckling check is needed. Column: largest value allowed.",
                "1",
                "λ_u",
            ),
            Output("check_needed", "Beam web: 1 if the buckling check is needed, 0 if not.", "1", "k_n"),
            Output("critical_stress", "Critical bending stress.", "MPa", "σ_cr"),
            Output("critical_shear", "Critical shear stress.", "MPa", "τ_cr"),
            Output("plasticity_factor", "Reduction for stress near the design strength.", "1", "ϑ"),
            Output("stiffener_width", "Least width of each stiffener of a pair.", "mm", "b_r"),
            Output("stiffener_thickness", "Least thickness for that width.", "mm", "t_r"),
            Output("stiffener_inertia", "Least second moment of area of the pair.", "mm**4", "I_r"),
            Output("spare_factor", "Factor on the limit for low stress.", "1", "k_σ"),
            Output("least_thickness", "Column: thickness that just meets the limit.", "mm", "t_min"),
        ),
        formulas=(
            "λ_p = h/t·sqrt(R/E), E = 70 000 N/mm²",
            "λ_u = 75·(1 − 95·R/E)·sqrt(R/E) (welded or extruded beam), 115·(1 − 123·R/E)·sqrt(R/E) (bolted)",
            "σ_cr = 30·R/λ_p²",
            "τ_cr = 10.3·(1 + 0.76/μ²)·R_s/(d/t·sqrt(R/E))², d and μ·d are the short and long side of the panel",
            "ϑ = 1 − 11·(σ_i/R − 0.7)²/(1 + 507·R/E) for σ_i > 0.7·R, σ_i = sqrt(4/9·σ² + 3·τ²)",
            "U = sqrt((σ/σ_cr)² + (τ/τ_cr)²)/(ϑ·γ_c) (beam)",
            "b_r = h/30 + 40 mm, t_r = b_r/12, I_r = 3·h·t³",
            "λ_u = c_1/sqrt(E/R + 507) for λ_r ≤ 1, c_5 for λ_r ≥ 5, linear between (column)",
            "k_σ = sqrt(R·φ/σ_N), from 1 to 1.5; k_σ·λ_u ≤ 5.3 (web), 1.3 (flange)",
            "U = λ_p/λ_u, t_min = h·sqrt(R/E)/λ_u (column)",
        ),
        assumptions=(
            SP_NOTE,
            "c_1 and c_5: 52, 3.1 (I); 46, 3.5 (H); 42, 2.5 (channel, box); 37, 2.25 (square box); flanges 14, 0.8 (I, T); "
            "15, 0.8 (channel); 14, 0.7 (equal angle).",
            "The stiffener sizes hold for pairs of stiffeners, one on each side.",
            "The print divides the flange slenderness limit by sqrt(E/R) in one place. The form with sqrt(R/E) is used.",
        ),
        limitations=(
            "Local stress from a load on the flange between stiffeners is not covered. Put a stiffener under each load.",
            "Lengthwise stiffeners are not covered.",
            "The limits for column webs hold for a web in even compression. A web with a stress gradient may be thinner.",
            "Lips and bulbs at the free edge are not counted.",
        ),
        sources=(
            sp128("7.5.2 to 7.5.6, formulas (40), (41), (49) to (53)", "Webs of beams and transverse stiffeners."),
            sp128("7.5.9, 7.5.13, 7.5.14, tables 21 and 22", "Webs and flanges of compression members."),
        ),
        related=("mechanical/A-3303", "mechanical/A-2406", "mechanical/A-5301"),
        formula=_formula,
    )
)
