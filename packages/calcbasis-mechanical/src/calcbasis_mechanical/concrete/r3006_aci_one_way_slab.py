"""mechanical/R-3006 — Least thickness and temperature steel of a one-way slab or beam (ACI 318-95)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._aci import (
    FY,
    GRADE_60,
    INCH,
    PSI,
    SCOPE_CODES,
    aci318,
    check_range,
    grade_60_or_more,
)

CALC_ID = "mechanical/R-3006"
PARTS = {
    "slab": {"simple": 20.0, "one_end_continuous": 24.0, "both_ends_continuous": 28.0, "cantilever": 10.0},
    "beam": {"simple": 16.0, "one_end_continuous": 18.5, "both_ends_continuous": 21.0, "cantilever": 8.0},
}


def _formula(v, ctx):
    fy, span = v["yield_strength"], v["span"] * 1000.0
    check_range("aci318_95", 30.0, fy, CALC_ID)
    part = PARTS[v["member"]][v["support"]]
    steel = 1.0 if abs(fy - GRADE_60) <= 0.7 else 0.4 + fy / PSI / 100000.0
    light = 1.0
    if v["unit_weight"] is not None:
        weight = v["unit_weight"] * 1000.0 / 9.80665 * 0.062427961
        if not 90.0 * (1.0 - 1e-3) <= weight <= 120.0 * (1.0 + 1e-3):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the rule covers lightweight concrete of 90 to 120 lb/ft³ (14.1 to 18.9 kN/m³).",
                hint="Leave unit_weight out for normal weight concrete.",
            )
        light = max(1.65 - 0.005 * weight, 1.09)
    least = span / part * steel * light
    result = {"least_thickness": least, "span_part": part, "steel_factor": steel, "light_factor": light}
    height = v["height"]
    if height is not None:
        if height < least * (1.0 - 1e-9):
            ctx.warn("calculate_deflection", "The member is thinner than Table 9.5(a) asks. Calculate its deflection.")
    if v["member"] == "slab":
        ratio = (
            max(0.0018 * GRADE_60 / fy, 0.0014) if fy > GRADE_60 + 0.7 else 0.0018 if grade_60_or_more(fy) else 0.0020
        )
        used = least if height is None else height
        result |= {
            "temperature_ratio": 100.0 * ratio,
            "temperature_steel": 1000.0 * ratio * used,
            "temperature_spacing": min(5.0 * used, 18.0 * INCH),
        }
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Least thickness and temperature steel of a one-way slab or beam (ACI 318-95)",
        version="1.0.0",
        summary="Thickness from which the deflection of a one-way slab or beam need not be calculated, and the shrinkage and temperature steel across a slab, to ACI 318-95, 9.5.2.1 and 7.12.",
        keywords=(
            "minimum thickness",
            "one-way slab",
            "span to depth",
            "shrinkage steel",
            "temperature steel",
            "deflection control",
            "lightweight concrete",
            "ACI 318",
            "单向板厚度",
            "最小厚度",
            "温度收缩钢筋",
            "分布钢筋",
            "美标板厚",
            "跨高比",
        ),
        inputs=(
            positive("span", "Span of the member, or clear length of a cantilever.", "m", "l"),
            Param(
                "member",
                "slab: solid one-way slab. beam: beam or ribbed one-way slab.",
                kind="choice",
                choices=("slab", "beam"),
            ),
            Param(
                "support",
                "How the span is supported.",
                kind="choice",
                choices=("simple", "one_end_continuous", "both_ends_continuous", "cantilever"),
            ),
            positive("height", "Thickness of the slab or height of the beam, to check it.", "mm", "h", False),
            FY,
            positive(
                "unit_weight",
                "Unit weight of structural lightweight concrete. Leave it out for normal weight concrete.",
                "kN/m**3",
                "w_c",
                False,
            ),
        ),
        outputs=(
            Output("least_thickness", "Thickness from which the deflection need not be calculated.", "mm", "h_min"),
            Output(
                "temperature_steel",
                "Slab: steel across the span per metre of width, for h or else for h_min.",
                "mm**2/m",
                "A_t",
            ),
            Output("temperature_ratio", "Slab: this steel over the area of the concrete.", "percent", "ρ_t"),
            Output("temperature_spacing", "Slab: largest spacing of this steel.", "mm", "s_t"),
            Output("span_part", "Divisor of the span in Table 9.5(a).", "1", "k"),
            Output("steel_factor", "Factor of the steel grade.", "1", "k_s"),
            Output("light_factor", "Factor of lightweight concrete.", "1", "k_w"),
        ),
        formulas=(
            "h_min = l/k·k_s·k_w",
            "slab: k = 20, 24, 28, 10, beam: k = 16, 18.5, 21, 8 for simple, one end, both ends, cantilever",
            "k_s = 0.4 + f_yk/100000 in psi, 1 for 60000 psi",
            "k_w = 1.65 − 0.005·w_c ≥ 1.09, w_c in lb/ft³",
            "A_t = ρ_t·h, s_t = 5·h ≤ 18 in",
            "ρ_t = 0.0020 below 60000 psi, 0.0018 at 60000 psi, 0.0018·60000/f_yk ≥ 0.0014 above",
        ),
        assumptions=("Bars of 413 to 414.4 MPa count as Grade 60.",),
        limitations=(
            SCOPE_CODES,
            "The table is only for members that carry no partitions or other parts that large deflections damage. Otherwise calculate the deflection.",
            "The temperature steel is for slabs with main bars in one direction whose ends can move. Held slabs may need more (7.12.1.2).",
        ),
        sources=(
            aci318("9.5.2.1", "Table 9.5(a)."),
            aci318("7.12", "Shrinkage and temperature steel."),
        ),
        related=(
            "mechanical/R-2606",
            "mechanical/R-3001",
            "mechanical/R-3005",
        ),
        formula=_formula,
    )
)
