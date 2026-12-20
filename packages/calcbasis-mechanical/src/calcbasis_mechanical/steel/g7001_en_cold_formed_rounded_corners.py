"""mechanical/G-7001 — allowance for rounded corners of cold-formed sections, EN 1993-1-3 5.1."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7001"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993_1_3 = Source(
    title="EN 1993-1-3, Eurocode 3: Design of steel structures — Part 1-3: Supplementary rules for cold-formed "
    "members and sheeting",
    publisher="CEN",
    license_status="method_cited",
    section="5.1 with figure 5.1 and expressions (5.1a) to (5.1d) (2006 edition)",
    note="Notional flat widths b_p measured to the midpoints of the corners; r_m = r + t/2 and g_r = r_m·(tan(φ/2) "
    "− sin(φ/2)). Approximate properties: A_g ≈ A_g,sh(1 − δ), I_g ≈ I_g,sh(1 − 2δ), I_w ≈ I_w,sh(1 − 4δ) with "
    "δ = 0.43·Σ r_j·φ_j/90° / Σ b_p,i. Rounded corners may be neglected for resistance when r ≤ 5t and "
    "r ≤ 0.10·b_p, but always count for stiffness; for r > 0.04·t·E/f_y the resistance is to be found by tests. "
    "Method cited; text not reproduced. Checked against a public copy of EN 1993-1-3:2006 (PDF pages 20 to 22) "
    "on 2026-12-20.",
)


def delta(radius: float, angle_deg: float, corners: float, flat_widths: float) -> float:
    """δ of expression (5.1d) for identical corners."""
    return 0.43 * corners * radius * angle_deg / 90.0 / flat_widths


def _formula(v, ctx):
    r, phi, n, bp_sum, t = v["internal_radius"], v["bend_angle"], v["corners"], v["flat_width_sum"], v["thickness"]
    d = delta(r, phi, n, bp_sum)
    rm = r + t / 2.0
    half = math.radians(phi) / 2.0
    out = {
        "reduction_delta": d,
        "gross_area": v["sharp_area"] * (1.0 - d),
        "midline_radius": rm,
        "corner_offset": rm * (math.tan(half) - math.sin(half)),
    }
    if v["sharp_inertia"] is not None:
        out["second_moment"] = v["sharp_inertia"] * (1.0 - 2.0 * d)
    if v["sharp_warping"] is not None:
        out["warping_constant"] = v["sharp_warping"] * (1.0 - 4.0 * d)
    limit = 0.04 * t * v["elastic_modulus"] / v["yield_strength"]
    out["test_radius_limit"] = limit
    if r > limit:
        ctx.warn(
            "tests_required",
            f"r = {r:.1f} mm exceeds 0.04·t·E/f_y = {limit:.1f} mm; EN 1993-1-3 5.1(6) asks for the resistance by tests.",
        )
    bp_min = v["smallest_flat_width"]
    if bp_min is not None:
        out["may_neglect_for_resistance"] = 1.0 if (r <= 5.0 * t and r <= 0.10 * bp_min) else 0.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rounded corner allowance for cold-formed sections (EN 1993-1-3 5.1)",
        version="1.0.0",
        summary=(
            "Corrects the area, second moment of area and warping constant of a cold-formed section computed "
            "with sharp corners for its rounded corners, by EN 1993-1-3 clause 5.1: δ = 0.43·Σ r·φ/90° / Σ b_p, "
            "A_g ≈ A_g,sh(1 − δ), I_g ≈ I_g,sh(1 − 2δ), I_w ≈ I_w,sh(1 − 4δ). Also gives the corner geometry "
            "r_m and g_r of figure 5.1, whether the corners may be neglected for resistance (r ≤ 5t and "
            "r ≤ 0.10·b_p) and the radius above which tests are required."
        ),
        keywords=(
            "EN 1993-1-3",
            "cold-formed",
            "rounded corners",
            "corner radius",
            "notional flat width",
            "section properties",
            "delta reduction",
            "idealized section",
            "Eurocode 3",
            "欧标",
            "冷弯型钢",
            "圆角影响",
            "截面特性",
            "名义平板宽度",
        ),
        inputs=(
            Param(
                "sharp_area",
                "Gross area A_g,sh of the idealised section with sharp corners.",
                unit="mm**2",
                symbol="A_g,sh",
                **_POS,
            ),
            Param(
                "flat_width_sum",
                "Sum Σb_p,i of the notional flat widths of all plane elements of the sharp-cornered section, "
                "measured between the intersections of the midlines.",
                unit="mm",
                symbol="Σb_p",
                **_POS,
            ),
            Param("internal_radius", "Internal radius r of the corners.", unit="mm", symbol="r", hard_min=0.0),
            Param(
                "bend_angle",
                "Angle φ between the two plane elements at each corner, for example 90.",
                unit="deg",
                symbol="φ",
                **_POS,
                hard_max=180.0,
            ),
            Param(
                "corners",
                "Number n of curved elements with this radius and angle.",
                symbol="n",
                hard_min=0.0,
                hard_max=40.0,
            ),
            Param("thickness", "Design core thickness t.", unit="mm", symbol="t", **_POS),
            Param("yield_strength", "Yield strength f_yb used for the test limit.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "sharp_inertia",
                "Second moment of area I_g,sh of the sharp-cornered section. Optional.",
                unit="mm**4",
                symbol="I_g,sh",
                required=False,
                **_POS,
            ),
            Param(
                "sharp_warping",
                "Warping constant I_w,sh of the sharp-cornered section. Optional.",
                unit="mm**6",
                symbol="I_w,sh",
                required=False,
                **_POS,
            ),
            Param(
                "smallest_flat_width",
                "Smallest notional flat width b_p, to check whether the corners may be neglected for resistance. "
                "Optional.",
                unit="mm",
                symbol="b_p,min",
                required=False,
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=210000.0,
                default_reason="210,000 MPa, the value EN 1993-1-1 gives for steel",
                **_POS,
            ),
        ),  # fmt: skip
        outputs=(
            Output("reduction_delta", "δ of expression (5.1d).", "1", "δ"),
            Output("gross_area", "A_g ≈ A_g,sh(1 − δ).", "mm**2", "A_g"),
            Output("second_moment", "I_g ≈ I_g,sh(1 − 2δ) (when given).", "mm**4", "I_g"),
            Output("warping_constant", "I_w ≈ I_w,sh(1 − 4δ) (when given).", "mm**6", "I_w"),
            Output(
                "may_neglect_for_resistance",
                "1 when r ≤ 5t and r ≤ 0.10·b_p,min, so corners may be ignored for resistance; 0 otherwise.",
                "1",
            ),
            Output("midline_radius", "r_m = r + t/2.", "mm", "r_m", intermediate=True),
            Output("corner_offset", "g_r = r_m·(tan(φ/2) − sin(φ/2)).", "mm", "g_r", intermediate=True),
            Output("test_radius_limit", "0.04·t·E/f_y, above which tests are required.", "mm", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "r_m = r + t/2;   g_r = r_m·(tan(φ/2) − sin(φ/2))",
            "δ = 0.43·Σ(r_j·φ_j/90°)/Σb_p,i   (5.1d)",
            "A_g ≈ A_g,sh(1 − δ);   I_g ≈ I_g,sh(1 − 2δ);   I_w ≈ I_w,sh(1 − 4δ)",
            "neglect for resistance if r ≤ 5t and r ≤ 0.10·b_p;   tests if r > 0.04·t·E/f_y",
        ),
        assumptions=("All n corners share the same internal radius and angle; split other sections into runs.",),
        limitations=(
            "Approximate method of 5.1(4); exact properties of the rounded section may be used instead.",
            "Stiffness properties always include the corner allowance, even when resistance may neglect it.",
        ),
        sources=(EN_1993_1_3,),
        related=("mechanical/G-7002", "mechanical/G-7003"),
        formula=_formula,
    )
)
