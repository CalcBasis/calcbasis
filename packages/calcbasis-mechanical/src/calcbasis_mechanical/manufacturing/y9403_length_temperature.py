"""mechanical/Y-9403 — temperature correction of a length measurement."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EXPANSION, scope_error

CALC_ID = "mechanical/Y-9403"


def _formula(v, ctx):
    a, b = v["part_expansion"], v["scale_expansion"]
    if max(abs(a), abs(b)) > 5e-4:
        raise scope_error(CALC_ID, "no solid expands so much.", "Give the coefficient in 1/K, about 11.5e-6 for steel.")
    part = v["part_temperature"] - 20.0
    scale = part if v["scale_temperature"] is None else v["scale_temperature"] - 20.0
    length = v["reading"]
    correction = length * (b * scale - a * part) / (1.0 + a * part)
    spread = v["temperature_error"] * (abs(a) + abs(b))
    spread += v["expansion_error"] / 100.0 * (abs(a * part) + abs(b * scale))
    if max(abs(part), abs(scale)) > 30.0:
        ctx.warn("far_from_reference", "More than 30 K from 20 °C: the coefficient itself changes with temperature.")
    return {
        "true_length": length + correction,
        "correction": 1000.0 * correction,
        "part_growth": 1000.0 * length * a * part,
        "scale_growth": 1000.0 * length * b * scale,
        "remaining_error": 1000.0 * length * spread,
        "per_degree": 1000.0 * length * a,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Temperature correction of a length measurement",
        version="1.0.0",
        summary="Length at 20 °C from a reading with part and scale at other temperatures and of other materials, the correction, and the error left by the uncertain temperatures and coefficients.",
        keywords=(
            "temperature correction",
            "length measurement",
            "thermal expansion",
            "20 °C",
            "reference temperature",
            "温度修正",
            "尺寸测量",
            "热膨胀",
            "标准温度",
        ),
        inputs=(
            Param(
                "reading",
                "Length read at the scale or gauge.",
                unit="mm",
                symbol="L_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "part_temperature",
                "Temperature of the part.",
                unit="degC",
                symbol="t_p",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "scale_temperature",
                "Temperature of the scale; that of the part if left out.",
                unit="degC",
                symbol="t_s",
                required=False,
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "part_expansion",
                "Coefficient of expansion of the part, about 11.5e-6 1/K for steel.",
                unit="1/K",
                symbol="α_p",
            ),
            Param("scale_expansion", "Coefficient of expansion of the scale.", unit="1/K", symbol="α_s"),
            Param(
                "temperature_error",
                "Error limit of each temperature.",
                unit="delta_degC",
                symbol="δ_t",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "expansion_error",
                "Error limit of each coefficient over its value.",
                unit="percent",
                symbol="δ_α",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
                hard_max=100.0,
            ),
        ),
        outputs=(
            Output("true_length", "Length at 20 °C.", "mm", "L_20"),
            Output("correction", "Correction to add to the reading.", "um", "K"),
            Output("part_growth", "Growth of the part against 20 °C.", "um", "ΔL_p"),
            Output("scale_growth", "Growth of the scale against 20 °C.", "um", "ΔL_s"),
            Output("remaining_error", "Greatest error left by the limits given.", "um", "f_t"),
            Output("per_degree", "Change of the reading per kelvin of the part.", "um/delta_degC", "e"),
        ),
        formulas=(
            "L_20 = L_m·(1 + α_s·(t_s − 20))/(1 + α_p·(t_p − 20))",
            "K = L_20 − L_m",
            "f_t = L_m·(δ_t·(α_p + α_s) + δ_α·(α_p·|t_p − 20| + α_s·|t_s − 20|))",
        ),
        assumptions=(
            "Part and scale each have one even temperature.",
            "The scale is right at 20 °C.",
        ),
        limitations=(
            "Bending by a temperature difference across the part is not covered.",
            "A part just machined or washed needs hours to reach an even temperature.",
        ),
        sources=(EXPANSION,),
        related=(
            "mechanical/Y-9402",
            "mechanical/Y-9404",
        ),
        formula=_formula,
    )
)
