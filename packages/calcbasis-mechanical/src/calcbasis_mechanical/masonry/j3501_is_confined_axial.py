"""mechanical/J-3501 — permissible compression of a confined masonry wall (IS 17848)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import is1905, is17848, is_stress_reduction

CALC_ID = "mechanical/J-3501"


def _formula(v, ctx):
    factor = is_stress_reduction(CALC_ID, v["slenderness"], v["eccentricity_ratio"])
    masonry = 0.25 * v["masonry_strength"]
    force = factor * (
        masonry * v["masonry_area"] + v["concrete_stress"] * v["concrete_area"] + 0.65 * v["bar_area"] * v["bar_stress"]
    )
    allowed = masonry * factor
    use = 1000.0 * v["axial_force"] / force
    out = {
        "utilization": use,
        "permissible_force": force / 1000.0,
        "reduction": factor,
        "permissible_stress": allowed,
        "force_utilization": use,
    }
    if v["axial_stress"] is not None:
        bending = v["bending_stress"] or 0.0
        out["stress_utilization"] = max(v["axial_stress"], (v["axial_stress"] + bending) / 1.25) / allowed
        out["least_stress"] = v["axial_stress"] - bending
        out["utilization"] = max(use, out["stress_utilization"])
        if out["least_stress"] < -1e-9:
            ctx.warn("tension", "Part of the section is in tension. IS 1905, 5.4.2 permits little or none.")
    if out["utilization"] > 1.0 + 1e-9:
        ctx.warn("overloaded", "The wall carries more than the code permits.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Permissible compression of a confined masonry wall (IS 17848)",
        version="1.0.0",
        summary="Permissible axial force of a wall with concrete tie-columns, and the check of its masonry under axial load with bending.",
        keywords=(
            "confined masonry",
            "tie-column",
            "permissible load",
            "combined stress",
            "约束砌体",
            "构造柱",
            "容许轴力",
            "偏心受压",
            "IS 17848",
            "Indian Standard",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param(
                "masonry_strength",
                "Specified compressive strength of the masonry, from mechanical/J-1110.",
                unit="MPa",
                symbol="f_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "masonry_area",
                "Net area of the masonry.",
                unit="mm**2",
                symbol="A_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "concrete_area",
                "Area of the concrete of the tie-columns, without bars.",
                unit="mm**2",
                symbol="A_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bar_area",
                "Area of the upright bars in the tie-columns.",
                unit="mm**2",
                symbol="A_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "concrete_stress",
                "Permissible stress of the concrete in direct compression, IS 456, Table 21.",
                unit="MPa",
                symbol="f_cc",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bar_stress",
                "Permissible stress of the bars, IS 456, Table 22.",
                unit="MPa",
                symbol="f_st",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "slenderness",
                "Slenderness ratio, from mechanical/J-1309.",
                symbol="SR",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "eccentricity_ratio",
                "Eccentricity of the load over the thickness.",
                symbol="r_e",
                required=False,
                default=0.0,
                default_reason="central load",
                hard_min=0.0,
            ),
            Param("axial_force", "Axial force on the wall.", unit="kN", symbol="N", hard_min=0.0),
            Param(
                "axial_stress",
                "Stress in the masonry from the axial force.",
                unit="MPa",
                symbol="f_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bending_stress",
                "Stress in the masonry from bending.",
                unit="MPa",
                symbol="f_2",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("permissible_force", "Permissible axial force.", "kN", "P_0"),
            Output("reduction", "Stress reduction factor.", "1", "k_s"),
            Output("permissible_stress", "Permissible axial stress of the masonry.", "MPa", "F_a"),
            Output("force_utilization", "Axial force over the permissible force.", "1", "u_P"),
            Output(
                "stress_utilization",
                "Stress over the permissible stress, the larger of axial and combined.",
                "1",
                "u_s",
            ),
            Output("least_stress", "Stress on the side that bending relieves; negative is tension.", "MPa", "f_min"),
        ),
        formulas=(
            "P_0 = (0.25·f_m·A_m + f_cc·A_c + 0.65·A_s·f_st)·k_s",
            "F_a = 0.25·f_m·k_s",
            "f_1 ≤ F_a, f_1 + f_2 ≤ 1.25·F_a",
        ),
        assumptions=(
            "Loads without load factors.",
            "Work out the stresses in the masonry on the transformed section, with the concrete counted by the ratio of the moduli.",
        ),
        limitations=(
            "Follows IS 17848:2022. The code was read in a scanned public copy with machine-read text; compare with the print before you build.",
            "The equation was also compared with the public draft of the National Building Code of India, Part 6, Section 4, of March 2025.",
            "Shear and earthquake checks are separate.",
        ),
        sources=(
            is17848("7.2.3 to 7.2.5", "Permissible force, combined stress and tension."),
            is1905("5.4.1.1, Table 9", "Stress reduction factor."),
        ),
        related=(
            "mechanical/J-1110",
            "mechanical/J-1309",
            "mechanical/J-3506",
        ),
        formula=_formula,
    )
)
