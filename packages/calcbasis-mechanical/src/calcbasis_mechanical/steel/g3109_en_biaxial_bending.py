"""mechanical/G-3109 — biaxial bending cross-section check, EN 1993-1-1 clause 6.2.9.1(6)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3109"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993 = Source(
    title="EN 1993-1-1:2005, Eurocode 3: Design of steel structures, Part 1-1: General rules and rules for buildings",
    publisher="CEN",
    license_status="method_cited",
    section="6.2.9.1(6)",
    note="For class 1 and 2 sections in biaxial bending: [M_y,Ed/M_N,y,Rd]^α + [M_z,Ed/M_N,z,Rd]^β ≤ 1. I and H "
    "sections: α = 2, β = 5·n but β ≥ 1. Circular hollow sections: α = β = 2. Rectangular hollow sections: "
    "α = β = 1.66/(1 − 1.13·n²) but ≤ 6. n = N_Ed/N_pl,Rd. Method cited; text not reproduced. "
    "Checked against the text of EN 1993-1-1:2005 (BS EN copy with the corrigenda) on 2026-12-18.",
)


def exponents(section: str, n: float) -> tuple[float, float]:
    """α and β of the biaxial bending criterion for the axial force ratio n."""
    if section == "i_or_h":
        return 2.0, max(5.0 * n, 1.0)
    if section == "circular_hollow":
        return 2.0, 2.0
    denominator = 1.0 - 1.13 * n**2
    value = 6.0 if denominator <= 0.0 else min(1.66 / denominator, 6.0)
    return value, value


def _formula(v, ctx):
    alpha, beta = exponents(v["section"], v["axial_ratio"])
    ratio_y = v["design_moment_y"] / v["moment_resistance_y"]
    ratio_z = v["design_moment_z"] / v["moment_resistance_z"]
    utilization = ratio_y**alpha + ratio_z**beta
    if utilization > 1.0 + 1e-9:
        ctx.warn("resistance_exceeded", f"The biaxial bending criterion gives {utilization:.2f}, above 1.0.")
    return {
        "utilization": utilization,
        "alpha": alpha,
        "beta": beta,
        "moment_ratio_y": ratio_y,
        "moment_ratio_z": ratio_z,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Biaxial bending of class 1 and 2 sections (EN 1993-1-1 6.2.9.1(6))",
        version="1.0.0",
        summary=(
            "Cross-section check for bending about both axes, with or without axial force, for class 1 and 2 "
            "sections to Eurocode 3. The two moment ratios are raised to exponents that depend on the shape and "
            "on the axial force, which is less severe than adding them directly. The moment resistances are the "
            "ones already reduced for axial force."
        ),
        keywords=(
            "EN 1993-1-1",
            "Eurocode 3",
            "6.2.9.1",
            "biaxial bending",
            "interaction exponents",
            "alpha beta",
            "MN,Rd",
            "plastic interaction",
            "欧标",
            "双向受弯",
            "截面校核",
            "相关公式指数",
        ),
        inputs=(
            Param(
                "section",
                "i_or_h: I and H sections. circular_hollow: CHS. rectangular_hollow: RHS and SHS.",
                kind="choice",
                choices=("i_or_h", "circular_hollow", "rectangular_hollow"),
            ),
            Param("design_moment_y", "Design moment about the major axis.", unit="kN*m", symbol="M_y,Ed", hard_min=0.0),
            Param("design_moment_z", "Design moment about the minor axis.", unit="kN*m", symbol="M_z,Ed", hard_min=0.0),
            Param(
                "moment_resistance_y",
                "Design plastic moment resistance about y reduced for the axial force (G-4101); M_pl,y,Rd when "
                "there is none.",
                unit="kN*m",
                symbol="M_N,y,Rd",
                **_POS,
            ),
            Param(
                "moment_resistance_z",
                "Design plastic moment resistance about z reduced for the axial force.",
                unit="kN*m",
                symbol="M_N,z,Rd",
                **_POS,
            ),
            Param(
                "axial_ratio",
                "n = N_Ed/N_pl,Rd.",
                symbol="n",
                default=0.0,
                default_reason="no axial force unless you give it",
                hard_min=0.0,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("utilization", "Value of the criterion; must not exceed 1.0.", "1"),
            Output("alpha", "Exponent on the major-axis ratio.", "1", "α", intermediate=True),
            Output("beta", "Exponent on the minor-axis ratio.", "1", "β", intermediate=True),
            Output("moment_ratio_y", "M_y,Ed/M_N,y,Rd.", "1", intermediate=True),
            Output("moment_ratio_z", "M_z,Ed/M_N,z,Rd.", "1", intermediate=True),
        ),
        formulas=(
            "[M_y,Ed/M_N,y,Rd]^α + [M_z,Ed/M_N,z,Rd]^β ≤ 1",
            "I and H sections: α = 2,   β = 5·n ≥ 1",
            "circular hollow sections: α = β = 2",
            "rectangular hollow sections: α = β = 1.66/(1 − 1.13·n²) ≤ 6",
        ),
        assumptions=("Class 1 or 2 cross-section; shear is low enough not to reduce the moment resistances.",),
        limitations=(
            "Class 3 sections use the elastic check (G-4102); class 4 sections are not covered.",
            "This is a cross-section check; member buckling is checked by clause 6.3.3 (G-4105).",
        ),
        sources=(EN_1993,),
        related=("mechanical/G-4101", "mechanical/G-4102", "mechanical/G-4104"),
        formula=_formula,
    )
)
