"""mechanical/L-1305 — rain load on roofs, ASCE 7-02 Chapter 8."""

from __future__ import annotations

from math import atan, degrees

from calcbasis import CalcError, Calculation, Output, Param, register

from ._asce7_02 import PSF, asce7_02, warn_edition

CALC_ID = "mechanical/L-1305"

PONDING_SLOPE = degrees(atan(0.25 / 12.0))
UNIT = 5.2 * PSF / 25.4  # kN/m² per mm of water


def _formula(v, ctx):
    warn_edition(ctx)
    static, head = v["static_head"], v["hydraulic_head"]
    out = {
        "rain_load": UNIT * (static + head),
        "static_load": UNIT * static,
        "water_depth": static + head,
    }
    if (v["roof_area"] is None) != (v["rainfall_intensity"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the drain flow needs both roof_area and rainfall_intensity.",
            hint="Give both, or leave both out.",
        )
    if v["roof_area"] is not None:
        out["drain_flow"] = v["roof_area"] * v["rainfall_intensity"] / 3600.0
        if head == 0.0:
            ctx.warn(
                "head_zero", "The hydraulic head is zero; that holds only where the water simply runs over a roof edge."
            )
    if v["slope"] is not None and v["slope"] < PONDING_SLOPE * (1.0 - 1e-9):
        ctx.warn(
            "check_ponding", "Below 1/4 in. per ft (1.19°) the roof must be checked for ponding instability (8.4)."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rain load on roofs with blocked primary drains (ASCE 7-02)",
        version="1.0.0",
        summary="Rain load on a roof to ASCE 7-02 from the static head up to the secondary drain and the hydraulic head above it, with the design flow of the secondary drain and the ponding check limit.",
        keywords=(
            "ASCE 7-02",
            "rain load",
            "secondary drainage",
            "overflow scupper",
            "static head hydraulic head",
            "roof ponding",
            "美标雨水荷载",
            "屋面积水",
            "溢流口",
            "次排水",
            "雨水荷载",
        ),
        inputs=(
            Param(
                "static_head",
                "Depth of water up to the inlet of the secondary drains, primary drains blocked.",
                unit="mm",
                symbol="d_s",
                hard_min=0.0,
                soft_max=300.0,
            ),
            Param(
                "hydraulic_head",
                "Depth of water above that inlet at the design flow, from drain data; zero for overflow along a whole edge.",
                unit="mm",
                symbol="d_h",
                hard_min=0.0,
                soft_max=200.0,
            ),
            Param(
                "roof_area",
                "Roof area served by one secondary drain, to report its flow.",
                unit="m^2",
                symbol="A",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rainfall_intensity",
                "Design rainfall intensity for the secondary drain.",
                unit="mm/h",
                symbol="i",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "slope",
                "Roof slope, to check the ponding limit.",
                unit="deg",
                symbol="θ",
                required=False,
                hard_min=0.0,
                hard_max=90.0,
            ),
        ),
        outputs=(
            Output("rain_load", "Rain load on the undeflected roof.", "kN/m^2", "R"),
            Output("static_load", "Part from the static head.", "kN/m^2", "R_s"),
            Output("water_depth", "Total depth of water.", "mm", "d"),
            Output("drain_flow", "Design flow of the secondary drain.", "L/s", "Q"),
        ),
        formulas=(
            "R = 5.2 (d_s + d_h) lb/ft², depths in inches (0.0098 kN/m² per mm)",
            "R_s = 5.2 d_s",
            "d = d_s + d_h",
            "Q = A i",
        ),
        assumptions=("The roof is undeflected and the primary drains are blocked.",),
        limitations=(
            "The hydraulic head is an input: take it from the drain maker or from the flow table in the commentary.",
            "The extra water from deflection (ponding) is not included.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "8.3, Eq. 8-1, 8.4, 8.5; commentary C8.3, Eq. C8-1 and examples 1 and 2",
                "Rain load from static and hydraulic head, drain flow and the slope limit for ponding.",
            ),
        ),
        related=(
            "mechanical/L-5002",
            "mechanical/L-1208",
        ),
        formula=_formula,
    )
)
