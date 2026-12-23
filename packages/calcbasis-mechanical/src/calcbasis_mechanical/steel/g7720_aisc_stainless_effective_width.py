"""mechanical/G-7720 — slender part of a stainless steel compression member, AISC 370-21 section E7.1."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

MODULUS = {"austenitic": 193000.0, "duplex": 200000.0}
FACTOR = {"stiffened": 4.0, "unstiffened": 0.425}


CALC_ID = "mechanical/G-7720"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    modulus, fy, critical = MODULUS[v["alloy_family"]], v["yield_strength"], v["critical_stress"]
    if critical > fy:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the critical stress is above the yield stress. No result is returned.",
            hint="Enter the critical stress of the member from G-7405.",
        )
    slender = v["part_width"] / v["part_thickness"]
    factor = FACTOR[v["part_type"]]
    local = v["local_buckling_stress"]
    if local is None:
        local = factor * pi**2 * modulus / (12.0 * (1.0 - 0.3**2)) / slender**2
    limit = v["slenderness_limit"] * sqrt(modulus / fy) * sqrt(fy / critical)
    if slender <= limit:
        ratio = 1.0
    else:
        root = sqrt(local / critical)
        scale, slope = (1.0, 0.22) if v["method"] == "cold_formed_tube" else (0.772, 0.10)
        ratio = min(scale * (1.0 - slope * root) * root, 1.0)
    effective = ratio * v["part_width"]
    removed = v["part_count"] * (v["part_width"] - effective) * v["part_thickness"]
    if removed >= v["gross_area"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the parts are larger than the gross area. No result is returned.",
            hint="Check the gross area and the number of slender parts.",
        )
    if ratio < 1.0:
        ctx.warn("slender_part", f"The part is slender. Only {100 * ratio:.0f} % of its width counts.")
    return {
        "effective_width": effective,
        "width_ratio": ratio,
        "effective_area": v["gross_area"] - removed,
        "slenderness": slender,
        "limit_at_critical_stress": limit,
        "local_stress": local,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Effective width of a slender part in a stainless column (AISC 370)",
        version="1.0.0",
        summary="Effective width of slender flanges, webs and tube walls of a stainless steel compression member, and the effective area, ANSI/AISC 370-21 section E7.1.",
        keywords=(
            "AISC 370",
            "stainless steel member",
            "不锈钢结构 美标",
            "stainless steel effective width",
            "slender element compression AISC 370",
            "AISC 370 E7",
            "stainless tube local buckling",
            "effective area stainless column",
            "不锈钢 有效宽度",
            "不锈钢 局部屈曲",
            "薄柔板件 不锈钢",
        ),
        inputs=(
            Param(
                "alloy_family",
                "Family of the stainless steel. It sets the modulus of elasticity: 193,000 MPa for austenitic and 200,000 MPa for duplex steel.",
                kind="choice",
                choices=("austenitic", "duplex"),
            ),
            Param("yield_strength", "Specified minimum yield stress.", unit="MPa", symbol="F_y", **_POS),
            Param(
                "critical_stress",
                "Critical stress of the member on its gross area, from G-7405.",
                unit="MPa",
                symbol="F_cr",
                **_POS,
            ),
            Param(
                "part_width",
                "Width of the part as Table B4.1 of the specification defines it.",
                unit="mm",
                symbol="b",
                **_POS,
            ),
            Param("part_thickness", "Thickness of the part.", unit="mm", symbol="t", **_POS),
            Param(
                "part_count",
                "Number of equal slender parts.",
                unit="1",
                symbol="n",
                default=1.0,
                default_reason="One part.",
                hard_max=8.0,
                **_POS,
            ),
            Param(
                "part_type",
                "stiffened: held along both edges, as a web or a tube wall. unstiffened: held along one edge, as half of a flange.",
                kind="choice",
                choices=("stiffened", "unstiffened"),
            ),
            Param(
                "slenderness_limit",
                "Coefficient of √(E/F_y) in the limiting ratio λ_r of Table B4.1a, for example 0.41 for a flange that projects from an I-shape.",
                unit="1",
                symbol="c_r",
                hard_max=5.0,
                **_POS,
            ),
            Param(
                "method",
                "general: rule for all sections. cold_formed_tube: the other rule that is allowed for cold-formed square and rectangular tubes.",
                kind="choice",
                choices=("general", "cold_formed_tube"),
                default="general",
                default_reason="Holds for all sections.",
            ),
            Param("gross_area", "Gross area of the section.", unit="mm**2", symbol="A_g", **_POS),
            Param(
                "local_buckling_stress",
                "Elastic local buckling stress of the full section from an analysis. Leave out to use the plate alone, which is safe.",
                unit="MPa",
                symbol="F_el",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("effective_area", "Effective area with the slender parts reduced.", "mm**2", "A_e"),
            Output("effective_width", "Effective width of one part.", "mm", "b_e"),
            Output("width_ratio", "Effective width over width.", "1", "b_e/b"),
            Output("slenderness", "Width over thickness.", "1", "λ", intermediate=True),
            Output("limit_at_critical_stress", "Largest ratio with the full width.", "1", "λ_lim", intermediate=True),
            Output("local_stress", "Elastic local buckling stress.", "MPa", "F_el", intermediate=True),
        ),
        formulas=(
            "λ = b/t, λ_r = c_r·√(E/F_y), λ_lim = λ_r·√(F_y/F_cr)",
            "F_el = k·π²·E/(12·(1 − ν²)·λ²), k = 4 stiffened, 0.425 unstiffened",
            "λ ≤ λ_lim: b_e = b",
            "general: b_e = 0.772·b·(1 − 0.10·√(F_el/F_cr))·√(F_el/F_cr)",
            "cold-formed tube: b_e = b·(1 − 0.22·√(F_el/F_cr))·√(F_el/F_cr)",
            "A_e = A_g − n·(b − b_e)·t",
        ),
        assumptions=("Poisson's ratio is 0.3.",),
        limitations=(
            "Run this page once for each kind of slender part.",
            "Round tubes have their own rule in section E7.2 of the specification.",
            "The cold-formed tube rule may not be used with the raised average yield stress.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 370-21, Specification for Structural Stainless Steel Buildings, June 11, 2021",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/globalassets/aisc/publications/standards/a370-21w.pdf",
                license_status="method_cited",
                section="Section E7.1, equations E7-1 to E7-6",
                note="Effective width of slender parts. Method cited; text not reproduced. Read on 2026-12-23.",
            ),
        ),
        related=("mechanical/G-7405",),
        formula=_formula,
    )
)
