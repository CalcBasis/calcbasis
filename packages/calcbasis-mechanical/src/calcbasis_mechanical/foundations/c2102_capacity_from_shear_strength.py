"""mechanical/C-2102 — bearing capacity from the shear strength of the soil (GB 50007, 5.2.5)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE, gb50007, not_negative, positive, zero

CALC_ID = "mechanical/C-2102"
RAISED_FROM = 22.0  # degrees; above it the code raises M_b above the theory


def capacity_factors(phi_deg: float) -> tuple[float, float, float]:
    """M_b, M_d and M_c for plastic zones one quarter of the width deep under a strip load."""
    if phi_deg < 1e-6:
        return 0.0, 1.0, math.pi
    phi = math.radians(phi_deg)
    cot = 1.0 / math.tan(phi)
    k = math.pi / (cot + phi - math.pi / 2.0)
    return k / 4.0, 1.0 + k, k * cot


def _formula(v, ctx):
    b, phi = v["width"], v["friction_angle"]
    if v["eccentricity"] > 0.033 * b * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the eccentricity of {v['eccentricity']:g} m is above 0.033·b = {0.033 * b:.3g} m.",
            hint="Use mechanical/C-2101 with a tested bearing capacity, or centre the load better.",
        )
    m_b, m_d, m_c = capacity_factors(phi)
    if v["width_factor"] is not None:
        m_b = v["width_factor"]
    elif phi > RAISED_FROM:
        ctx.warn(
            "low_width_factor",
            f"Above 22° Table 5.2.5 has a larger M_b than the theoretical {m_b:.3g} used here, so the result is on the safe side. "
            "Read M_b from the table and enter it as width_factor for the full value.",
        )
    counted = min(b, 6.0)
    if v["soil"] == "sand":
        counted = max(counted, 3.0)
    parts = (
        m_b * v["unit_weight_below"] * counted,
        m_d * v["unit_weight_above"] * v["depth"],
        m_c * v["cohesion"],
    )
    return {
        "bearing_capacity": sum(parts),
        "width_part": parts[0],
        "depth_part": parts[1],
        "cohesion_part": parts[2],
        "used_width_factor": m_b,
        "depth_factor": m_d,
        "cohesion_factor": m_c,
        "counted_width": counted,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bearing capacity from the shear strength of the soil (GB 50007)",
        version="1.0.0",
        summary=(
            "Characteristic bearing capacity f_a from friction angle and cohesion with the factors M_b, M_d and M_c, for "
            "loads that are nearly centred, to GB 50007-2011, 5.2.5."
        ),
        keywords=(
            "bearing capacity",
            "friction angle cohesion",
            "critical edge pressure",
            "shear strength",
            "抗剪强度指标",
            "承载力系数",
            "地基承载力特征值",
            "内摩擦角",
            "粘聚力",
            "GB 50007",
        ),
        inputs=(
            Param(
                "friction_angle",
                "Characteristic friction angle of the soil within one width below the base.",
                unit="deg",
                symbol="φ_k",
                hard_min=0.0,
                hard_max=40.0,
                range_reason="Table 5.2.5 ends at 40°",
            ),
            not_negative(
                "cohesion", "Characteristic cohesion of the soil within one width below the base.", "kPa", "c_k"
            ),
            positive("width", "Width of the base, the shorter side.", "m", "b"),
            not_negative("depth", "Depth of the base below the outside ground level.", "m", "d"),
            positive(
                "unit_weight_below",
                "Unit weight of the soil below the base; buoyant below ground water.",
                "kN/m**3",
                "γ",
            ),
            positive(
                "unit_weight_above",
                "Mean unit weight of the soil above the base; effective weight below ground water.",
                "kN/m**3",
                "γ_m",
            ),
            Param(
                "soil",
                "Kind of soil. For sand a width below 3 m counts as 3 m.",
                kind="choice",
                choices=("other", "sand"),
                default="other",
                default_reason="the real width counts, which is on the safe side",
            ),
            zero(
                "eccentricity", "Eccentricity of the load, to check the limit of the method.", "m", "e", "centred load"
            ),
            not_negative(
                "width_factor", "M_b from Table 5.2.5, for friction angles above 22°.", "1", "M_b0", False, hard_max=5.8
            ),
        ),
        outputs=(
            Output("bearing_capacity", "Characteristic bearing capacity.", "kPa", "f_a"),
            Output("width_part", "Part from the width.", "kPa", "f_b"),
            Output("depth_part", "Part from the depth.", "kPa", "f_d"),
            Output("cohesion_part", "Part from the cohesion.", "kPa", "f_c"),
            Output("used_width_factor", "Factor for the width.", "1", "M_b", intermediate=True),
            Output("depth_factor", "Factor for the depth.", "1", "M_d", intermediate=True),
            Output("cohesion_factor", "Factor for the cohesion.", "1", "M_c", intermediate=True),
            Output("counted_width", "Width that counts.", "m", "b_1", intermediate=True),
        ),
        formulas=(
            "f_a = f_b + f_d + f_c = M_b·γ·b_1 + M_d·γ_m·d + M_c·c_k",
            "k = π/(cot φ_k + φ_k − π/2), M_b = k/4, M_d = 1 + k, M_c = k·cot φ_k",
            "φ_k = 0: M_b = 0, M_d = 1, M_c = π",
            "b_1 = min(b, 6 m), for sand not below 3 m; e ≤ 0.033·b",
        ),
        assumptions=(
            "The factors come from the theory of the pressure at which plastic zones reach b/4 below a strip load. They agree "
            "with Table 5.2.5 of the code, except for M_b above 22°, which the code raises.",
            "Friction angle and cohesion are characteristic values, reduced from the tests by Appendix E of the code.",
        ),
        limitations=(
            SCOPE,
            "The settlement has to be checked as well.",
            "Only for an eccentricity up to 0.033 times the width.",
        ),
        sources=(
            gb50007(
                "5.2.5, expression (5.2.5)",
                "Formula, limits of the width and of the eccentricity. Table 5.2.5 is not copied; it served as a check.",
            ),
        ),
        related=("mechanical/C-2101", "mechanical/C-2104", "mechanical/C-2105"),
        formula=_formula,
    )
)
