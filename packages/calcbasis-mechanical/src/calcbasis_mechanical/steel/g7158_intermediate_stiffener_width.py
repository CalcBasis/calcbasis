"""mechanical/G-7158 — effective width of a flange with intermediate stiffeners, AISI S100-16 appendix 1, 1.4.1."""

from __future__ import annotations

from math import pi, sin, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aisi_s100 import E_STEEL, s100

CALC_ID = "mechanical/G-7158"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def stiffened_width(v, calc_id, cap=2.0):
    """Section 1.4.1.2 for the inputs of this calculation; cap is the greatest factor R_w."""
    width, t, sub = v["flat_width"], v["thickness"], v["largest_sub_width"]
    rows = v["stiffeners"]
    if sub >= width or any(row["position"] >= width for row in rows):
        raise CalcError(
            "invalid_value",
            f"{calc_id}: every stiffener and part must lie within the width b_o. No result is returned.",
            hint="Positions are measured from one edge of the flat element.",
        )
    bending = area = 0.0
    for row in rows:
        weight = sin(pi * row["position"] / width) ** 2
        bending += 10.92 * row["inertia"] / (width * t**3) * weight
        area += row["area"] / (width * t) * weight
    full = (2.0 * bending + 1.0) ** 0.25
    half_wave = full
    brace = v["brace_spacing"]
    if brace is not None and brace < full * width:
        half_wave = brace / width
    k_d = ((1.0 + half_wave**2) ** 2 + 2.0 * bending) / (half_wave**2 * (1.0 + 2.0 * area))
    k_loc = 4.0 * (width / sub) ** 2
    slope = width / v["adjoining_width"]
    modifier = min(cap, 2.0 if slope < 1.0 else max((11.0 - slope) / 5.0, 0.5))
    k = min(modifier * k_d, k_loc)
    critical = k * pi**2 * E_STEEL / (12.0 * (1.0 - 0.3**2)) * (t / width) ** 2
    slenderness = sqrt(v["stress"] / critical)
    rho = 1.0 if slenderness <= 0.673 else (1.0 - 0.22 / slenderness) / slenderness
    return {
        "effective_width": rho * v["gross_area"] / t,
        "effective_area": rho * v["gross_area"],
        "reduction": rho,
        "governing_mode": 2.0 if modifier * k_d < k_loc else 1.0,
        "buckling_coefficient": k,
        "distortional_coefficient": k_d,
        "local_coefficient": k_loc,
        "modifier": modifier,
        "wave_ratio": half_wave,
        "critical_stress": critical,
        "slenderness": slenderness,
    }


def _formula(v, ctx):
    return stiffened_width(v, CALC_ID)


register(
    Calculation(
        id=CALC_ID,
        name="Effective width of a compression flange with intermediate stiffeners (AISI S100)",
        version="1.0.0",
        summary=(
            "Effective width of a uniformly compressed flange of steel deck, hat or panel sections with one or more "
            "intermediate stiffeners of any size and place, for local buckling between them and buckling of the whole flange."
        ),
        keywords=(
            "effective width intermediate stiffeners",
            "multiple stiffened compression flange steel deck",
            "AISI S100 1.4.1 plate buckling coefficient stiffener",
            "hat section panel flange stiffener distortional buckling",
            "中间加劲肋 有效宽度 冷弯型钢",
            "压型钢板 受压翼缘 加劲 有效宽度 AISI S100",
            "多道加劲肋 板件 屈曲系数 美标",
        ),
        inputs=(
            Param("flat_width", "Total flat width of the element between its webs.", unit="mm", symbol="b_o", **_POS),
            Param("largest_sub_width", "Largest flat width between stiffeners.", unit="mm", symbol="b_p", **_POS),
            Param("thickness", "Thickness.", unit="mm", symbol="t", **_POS),
            Param("gross_area", "Gross area of the element with its stiffeners.", unit="mm^2", symbol="A_g", **_POS),
            Param(
                "adjoining_width",
                "Smallest width of the adjoining elements, such as the web.",
                unit="mm",
                symbol="h",
                **_POS,
            ),
            Param("stress", "Uniform compressive stress in the element.", unit="MPa", symbol="f", **_POS),
            Param(
                "stiffeners",
                "Stiffeners, one row each.",
                kind="table",
                min_rows=1,
                max_rows=20,
                fields=(
                    Param("position", "Distance from the edge of the element.", unit="mm", symbol="c", **_POS),
                    Param("area", "Area of the stiffener.", unit="mm^2", symbol="A_s", **_POS),
                    Param(
                        "inertia",
                        "Moment of inertia about the plane of the flat parts.",
                        unit="mm^4",
                        symbol="I_sp",
                        **_POS,
                    ),
                ),
            ),
            Param(
                "brace_spacing",
                "Distance between supports that keep the whole flange from buckling. Left out: none.",
                unit="mm",
                symbol="L_br",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("effective_width", "Effective width, at the centroid of the element.", "mm", "b_e"),
            Output("effective_area", "Effective area.", "mm^2", "A_e"),
            Output("reduction", "Reduction factor.", "1", "ρ"),
            Output("governing_mode", "1 = local between the stiffeners, 2 = whole flange with them.", "1"),
            Output("buckling_coefficient", "Plate buckling coefficient.", "1", "k", intermediate=True),
            Output("distortional_coefficient", "Coefficient for the whole flange.", "1", "k_d", intermediate=True),
            Output("local_coefficient", "Coefficient between the stiffeners.", "1", "k_loc", intermediate=True),
            Output("modifier", "Factor for the restraint by the webs.", "1", "R_w", intermediate=True),
            Output("wave_ratio", "Half-wave length over width.", "1", "β", intermediate=True),
            Output("critical_stress", "Elastic buckling stress.", "MPa", "F_cr", intermediate=True),
            Output("slenderness", "Slenderness.", "1", "λ", intermediate=True),
        ),
        formulas=(
            "b_e = ρ·A_g/t, ρ = 1 (λ ≤ 0.673), (1 − 0.22/λ)/λ above",
            "λ = √(f/F_cr), F_cr = k·π²·E/(12·(1 − 0.3²))·(t/b_o)²",
            "k = min(R_w·k_d, k_loc), k_loc = 4·(b_o/b_p)²",
            "R_w = 2 (b_o/h < 1), (11 − b_o/h)/5 ≥ 0.5 above",
            "k_d = [(1 + β²)² + 2·Σγ_i·ω_i]/[β²·(1 + 2·Σδ_i·ω_i)]",
            "β = (2·Σγ_i·ω_i + 1)^0.25, L_br/b_o if that is less",
            "γ_i = 10.92·I_sp,i/(b_o·t³), δ_i = A_s,i/(b_o·t), ω_i = sin²(π·c_i/b_o)",
        ),
        assumptions=(
            "The element is uniformly compressed and has a web on both edges.",
            "For deflections, enter the stress under service load instead of the stress at the strength.",
        ),
        limitations=(
            "Flanges with a lip on one edge need the extra rules of section 1.4.2.",
            "The stiffeners run along the member over its full length.",
        ),
        sources=(s100("appendix 1, 1.4.1, 1.4.1.1, 1.4.1.2"),),
        related=("mechanical/G-7117", "mechanical/G-7119", "mechanical/G-7159"),
        formula=_formula,
    )
)
