"""mechanical/G-3110 — lateral-torsional buckling by the second generation of Eurocode 3."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3110"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

SHAPES = {"uniform": 1.0, "uniform_load": 1.05, "point_load": 1.10}


def _formula(v, ctx):
    fy, modulus = v["yield_strength"], v["elastic_modulus"]
    shape = v["moment_shape"]
    if shape == "one_end_fixed":
        ratio = v["moment_ratio"]
        if ratio is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: moment_shape = one_end_fixed needs moment_ratio. No result is returned.",
                hint="Enter M_0/M_h, midspan moment of the simple beam over the moment at the fixed end.",
            )
        factor = 1.05 if ratio >= 1.47 else 1.25 + 0.5 * ratio**2 - 0.275 * ratio**4
    elif shape == "given":
        factor = v["moment_factor"]
        if factor is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: moment_shape = given needs moment_factor. No result is returned.",
                hint="Enter f_M, or choose uniform to stay on the safe side.",
            )
    else:
        factor = SHAPES[shape]
    if v["imperfection_factor"] is not None:
        alpha = v["imperfection_factor"]
    else:
        slim = v["beam_depth"] / v["flange_width"]
        if slim <= 1.2 or v["flange_thickness"] > 40.0:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the built-in imperfection factor needs h/b above 1.2 and a flange of 40 mm or less. No result is returned.",
                hint="Take the factor for your section from table 8.5 of EN 1993-1-1:2022 and enter it as imperfection_factor.",
            )
        alpha = min(0.12 * sqrt(v["elastic_modulus_y"] / v["elastic_modulus_z"]), 0.34)
    euler = pi**2 * modulus * v["inertia_z"] * 1e4 / v["buckling_length_z"] ** 2
    weak = sqrt(v["area"] * fy / euler)
    twist = sqrt(v["section_modulus"] * fy * 1e3 / (v["critical_moment"] * 1e6))
    phi = 0.5 * (1.0 + factor * ((twist / weak) ** 2 * alpha * (weak - 0.2) + twist**2))
    inside = phi**2 - factor * twist**2
    if weak <= 0.2 or inside <= 0.0:
        chi = 1.0
    else:
        chi = min(factor / (phi + sqrt(inside)), 1.0)
    out = {"reduction_factor": chi}
    if twist <= v["plateau"]:
        out["reduction_factor"] = chi = 1.0
        ctx.warn(
            "no_reduction",
            f"The slenderness {twist:.2f} is within the plateau of {v['plateau']:.2f}, so buckling does not reduce the resistance.",
        )
    resistance = chi * v["section_modulus"] * fy / 1e3 / v["gamma_m1"]
    out |= {
        "bending_resistance": resistance,
        "slenderness": twist,
        "weak_axis_slenderness": weak,
        "imperfection_used": alpha,
        "moment_factor_used": factor,
        "auxiliary_factor": phi,
        "weak_axis_critical_force": euler / 1e3,
    }
    if v["moment"] is not None:
        out["use"] = v["moment"] / resistance
        if out["use"] > 1.0:
            ctx.warn("resistance_exceeded", "The design moment is above the buckling resistance.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Lateral-torsional buckling by EN 1993-1-1:2022 (second generation Eurocode 3)",
        version="1.0.0",
        summary="Buckling resistance moment of a doubly symmetric I or H section by the new formula of the second generation of Eurocode 3, clause 8.3.2.3(3), with the factor f_M for the moment diagram.",
        keywords=(
            "EN 1993-1-1:2022 lateral torsional buckling",
            "second generation Eurocode 3 LTB",
            "new Eurocode 3 beam buckling",
            "f_M factor",
            "8.3.2.3 lateral torsional buckling",
            "prEN 1993-1-1:2020",
            "欧标 2022 侧扭屈曲",
            "新版欧标 梁 弯扭屈曲",
            "第二代欧洲规范 钢梁",
        ),
        inputs=(
            Param(
                "section_modulus",
                "Section modulus about the strong axis: plastic for class 1 and 2, elastic for class 3, effective for class 4.",
                unit="cm**3",
                symbol="W_y",
                **_POS,
            ),
            Param("yield_strength", "Yield strength.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "critical_moment",
                "Elastic critical moment for lateral-torsional buckling, from G-3111 or software.",
                unit="kN*m",
                symbol="M_cr",
                **_POS,
            ),
            Param("area", "Area of the section.", unit="mm**2", symbol="A", **_POS),
            Param("inertia_z", "Second moment of area about the weak axis.", unit="cm**4", symbol="I_z", **_POS),
            Param("buckling_length_z", "Buckling length about the weak axis.", unit="mm", symbol="L_cr,z", **_POS),
            Param(
                "elastic_modulus_y",
                "Elastic section modulus about the strong axis.",
                unit="cm**3",
                symbol="W_el,y",
                **_POS,
            ),
            Param(
                "elastic_modulus_z",
                "Elastic section modulus about the weak axis.",
                unit="cm**3",
                symbol="W_el,z",
                **_POS,
            ),
            Param("beam_depth", "Depth of the section.", unit="mm", symbol="h", **_POS),
            Param("flange_width", "Width of the section.", unit="mm", symbol="b", **_POS),
            Param("flange_thickness", "Thickness of the flange.", unit="mm", symbol="t_f", **_POS),
            Param(
                "moment_shape",
                "uniform: constant moment, also on the safe side for any other shape. uniform_load: beam on pinned ends with uniform load. point_load: pinned ends with a load at midspan. one_end_fixed: uniform load with one fixed end. given: enter moment_factor.",
                kind="choice",
                choices=("uniform", "uniform_load", "point_load", "one_end_fixed", "given"),
                default="uniform",
                default_reason="On the safe side.",
            ),
            Param(
                "moment_ratio",
                "Midspan moment of the simple beam over the moment at the fixed end, for one_end_fixed.",
                unit="1",
                symbol="M_0/M_h",
                required=False,
                **_POS,
            ),
            Param(
                "moment_factor",
                "Factor for the moment diagram, from table 8.6 of the standard.",
                unit="1",
                symbol="f_M",
                required=False,
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "imperfection_factor",
                "Imperfection factor from table 8.5 of the standard. Leave out for a rolled section with h/b above 1.2 and a flange of 40 mm or less.",
                unit="1",
                symbol="α_LT",
                required=False,
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "plateau",
                "Slenderness up to which no reduction is needed. The recommended value in the new standard is 0.4, and countries may choose another.",
                unit="1",
                symbol="λ_LT,0",
                default=0.2,
                default_reason="The formula alone, without the jump at 0.4.",
                hard_max=0.4,
                **_POS,
            ),
            Param(
                "gamma_m1",
                "Partial factor for buckling.",
                unit="1",
                symbol="γ_M1",
                default=1.0,
                default_reason="Recommended value of EN 1993-1-1.",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=210000.0,
                default_reason="Value of EN 1993-1-1.",
                **_POS,
            ),
            Param("moment", "Design moment.", unit="kN*m", symbol="M_Ed", required=False, hard_min=0.0),
        ),
        outputs=(
            Output("bending_resistance", "Buckling resistance moment.", "kN*m", "M_b,Rd"),
            Output("use", "Design moment over resistance.", "1", "U"),
            Output("reduction_factor", "Reduction factor.", "1", "χ_LT"),
            Output("slenderness", "Slenderness for lateral-torsional buckling.", "1", "λ_LT"),
            Output("weak_axis_slenderness", "Slenderness for flexural buckling about the weak axis.", "1", "λ_z"),
            Output("imperfection_used", "Imperfection factor used.", "1", "α_LT,used"),
            Output("moment_factor_used", "Factor used for the moment diagram.", "1", "f_M,used"),
            Output("auxiliary_factor", "Auxiliary value.", "1", "Φ_LT", intermediate=True),
            Output(
                "weak_axis_critical_force",
                "Critical force for buckling about the weak axis.",
                "kN",
                "N_cr,z",
                intermediate=True,
            ),
        ),
        formulas=(
            "λ_LT = √(W_y·f_y/M_cr)",
            "N_cr,z = π²·E·I_z/L_cr,z², λ_z = √(A·f_y/N_cr,z)",
            "rolled, h/b > 1.2, t_f ≤ 40 mm: α_LT = 0.12·√(W_el,y/W_el,z) ≤ 0.34",
            "Φ_LT = 0.5·(1 + f_M·((λ_LT/λ_z)²·α_LT·(λ_z − 0.2) + λ_LT²))",
            "χ_LT = f_M/(Φ_LT + √(Φ_LT² − f_M·λ_LT²)) ≤ 1",
            "f_M = 1.0 (uniform), 1.05 (uniform load), 1.10 (point load)",
            "one end fixed, m = M_0/M_h < 1.47: f_M = 1.25 + 0.5·m² − 0.275·m⁴",
            "one end fixed, m ≥ 1.47: f_M = 1.05",
            "M_b,Rd = χ_LT·W_y·f_y/γ_M1",
        ),
        assumptions=("The section is doubly symmetric, and its ends cannot twist or move sideways.",),
        limitations=(
            "The formula was read in an article about the final draft of the standard. Check table 8.5, table 8.6 and the National Annex before you use the result in a project.",
            "The new rule gives up to about 14 % less resistance than the present one for beams. See G-3105 for the present rule.",
            "Sections that are not doubly symmetric use the general case, which stays as in G-3104.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="D. Brown, Proposed revisions to lateral torsional buckling, New Steel Construction, June 2021",
                publisher="New Steel Construction (SCI and BCSA)",
                url="https://www.newsteelconstruction.com/wp/wp-content/uploads/2021/06/NSCJune2021-Tech.pdf",
                license_status="method_cited",
                section="pages 28 to 31, tables 2 and 3",
                note="Formulas of clause 8.3.2.3(3) of the revised EN 1993-1-1 and two worked beams. Method cited; text not reproduced. Read on 2026-12-23.",
            ),
        ),
        related=(
            "mechanical/G-3104",
            "mechanical/G-3105",
            "mechanical/G-2207",
        ),
        formula=_formula,
    )
)
