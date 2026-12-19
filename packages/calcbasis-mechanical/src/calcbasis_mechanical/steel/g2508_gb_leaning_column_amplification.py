"""mechanical/G-2508 — GB 50017 storey-based effective length factor and leaning columns."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2508"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="8.3.1, item 1, expressions (8.3.1-2) to (8.3.1-5)",
    note="Unbraced frames. With leaning (pin-ended) columns the effective length factor of the frame columns "
    "is multiplied by η = √(1 + Σ(N_1/h_1)/Σ(N_f/h_f)); the leaning columns themselves use 1.0. When the "
    "columns of a storey have different N/I, μ_i = √(N_Ei/N_i·1.2/K·Σ(N_i/h_i)) with N_Ei = π²·E·I_i/h_i² and "
    "K the storey sway stiffness; with leaning columns "
    "μ_i = √(N_Ei/N_i·(1.2·Σ(N_i/h_i) + Σ(N_1j/h_j))/K). A value below 1.0 is taken as 1.0. Method cited; "
    "text not reproduced. Checked against a public online copy of the text of GB 50017-2017 on 2026-12-19.",
)


def amplification(frame_sum: float, leaning_sum: float) -> float:
    """η of (8.3.1-2)."""
    return math.sqrt(1.0 + leaning_sum / frame_sum)


def storey_factor(euler: float, force: float, stiffness: float, frame_sum: float, leaning_sum: float = 0.0) -> float:
    """μ_i of (8.3.1-3) or (8.3.1-5) before the lower limit of 1.0; consistent units."""
    return math.sqrt(euler / force * (1.2 * frame_sum + leaning_sum) / stiffness)


def _formula(v, ctx):
    frame_sum, leaning_sum = v["frame_load_sum"], v["leaning_load_sum"]  # kN/m = N/mm
    out = {"amplification": amplification(frame_sum, leaning_sum)}
    if v["simple_factor"] is not None:
        out["amplified_factor"] = out["amplification"] * v["simple_factor"]
    names = ("storey_stiffness", "axial_force", "inertia", "column_height")
    given = [n for n in names if v[n] is not None]
    if given and len(given) < len(names):
        raise CalcError(
            "invalid_value",
            "The storey-based factor needs storey_stiffness, axial_force, inertia and column_height together.",
            hint="Enter all four, or none to get the amplification η only.",
        )
    if given:
        height = v["column_height"]
        euler = math.pi**2 * v["elastic_modulus"] * v["inertia"] / height**2
        raw = storey_factor(euler, v["axial_force"] * 1e3, v["storey_stiffness"] * 1e3, frame_sum, leaning_sum)
        out["euler_force"] = euler * 1e-3
        out["storey_factor_raw"] = raw
        out["storey_factor"] = max(raw, 1.0)
        out["effective_length"] = out["storey_factor"] * height
        if raw < 1.0:
            ctx.warn("factor_raised", f"The expression gives μ_i = {raw:.3f}; 1.0 is used.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Leaning columns and storey-based effective length (GB 50017)",
        version="1.0.0",
        summary=(
            "Effective length of columns in an unbraced frame, GB 50017 clause 8.3.1: the amplification η for "
            "frame columns that also stabilise leaning (pin-ended) columns, and the storey-based factor μ_i "
            "from the storey sway stiffness for columns with different N/I, with or without leaning columns."
        ),
        keywords=(
            "GB 50017 leaning column amplification",
            "leaning column effective length frame",
            "storey buckling effective length factor",
            "sway stiffness effective length",
            "摇摆柱",
            "带摇摆柱框架计算长度",
            "计算长度放大系数 η",
            "层侧移刚度 计算长度系数",
        ),
        inputs=(
            Param(
                "frame_load_sum",
                "Sum over the frame columns of the storey of axial force divided by column height, Σ(N_f/h_f).",
                unit="kN/m",
                symbol="Σ(N_f/h_f)",
                **_POS,
            ),
            Param(
                "leaning_load_sum",
                "The same sum over the leaning columns of the storey, Σ(N_1/h_1).",
                unit="kN/m",
                symbol="Σ(N_1/h_1)",
                default=0.0,
                default_reason="No leaning columns unless stated.",
                hard_min=0.0,
            ),
            Param(
                "simple_factor",
                "Factor μ of the frame column without leaning columns (G-2503), to be amplified by η.",
                symbol="μ",
                required=False,
                **_POS,
            ),
            Param(
                "storey_stiffness",
                "Storey sway stiffness: force for unit relative storey displacement.",
                unit="kN/mm",
                symbol="K",
                required=False,
                **_POS,
            ),
            Param(
                "axial_force", "Axial force of the column considered.", unit="kN", symbol="N_i", required=False, **_POS
            ),
            Param(
                "inertia",
                "Moment of inertia of that column in the plane of the frame.",
                unit="mm**4",
                symbol="I_i",
                required=False,
                **_POS,
            ),
            Param("column_height", "Height of that column.", unit="mm", symbol="h_i", required=False, **_POS),
            Param(
                "elastic_modulus",
                "Elastic modulus.",
                unit="MPa",
                symbol="E",
                default=206000.0,
                default_reason="GB 50017 Table 4.4.8.",
                **_POS,
            ),
        ),
        outputs=(
            Output("amplification", "Factor on μ of the frame columns for leaning columns.", "1", "η"),
            Output("amplified_factor", "η·μ.", "1", "ημ"),
            Output("storey_factor", "Storey-based effective length factor, not less than 1.0.", "1", "μ_i"),
            Output("effective_length", "μ_i·h_i.", "mm", "H_0"),
            Output("storey_factor_raw", "μ_i before the lower limit.", "1", "μ_i,0", intermediate=True),
            Output("euler_force", "N_Ei = π²·E·I_i/h_i².", "kN", "N_Ei", intermediate=True),
        ),
        formulas=(
            "η = √(1 + Σ(N_1/h_1)/Σ(N_f/h_f))",
            "μ_i = √(N_Ei/N_i · 1.2/K · Σ(N_i/h_i))",
            "μ_i = √(N_Ei/N_i · (1.2·Σ(N_i/h_i) + Σ(N_1j/h_j))/K) with leaning columns",
            "N_Ei = π²·E·I_i/h_i²; μ_i ≥ 1.0",
        ),
        assumptions=("First-order elastic analysis of an unbraced frame.",),
        limitations=(
            "Leaning columns themselves are designed with an effective length factor of 1.0.",
            "The storey sway stiffness comes from a frame analysis; it is not computed here.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-2503", "mechanical/G-9106", "mechanical/G-2302"),
        formula=_formula,
    )
)
