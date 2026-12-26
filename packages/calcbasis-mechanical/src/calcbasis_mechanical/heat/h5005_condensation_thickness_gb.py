"""mechanical/H-5005 — thickness against condensation to GB 50264."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import scope_error
from ._gb50264 import (
    AIR,
    BODY,
    CORRECTION_COLD,
    DEW,
    HUMIDITY,
    LAMBDA,
    MEDIUM,
    PIPE,
    SURFACE_FIXED,
    bare_diameter,
    dew,
    gb50264,
    outer_diameter,
    performance,
    rounded,
)

CALC_ID = "mechanical/H-5005"


SWEATING = gb50264(
    "Clauses 5.3.1, 5.3.7, 5.3.9, 5.9.1 and 5.9.4",
    "Read for the equations of one layer against condensation, the surface 0.3 °C above the dew point, the surface "
    "coefficient 8.141 W/(m²·K) and the correction K. The code takes the dew point from its table C.0.2; here it "
    "follows from the saturation pressure of water.",
)


def _formula(v, ctx):
    inner, air, cold = bare_diameter(CALC_ID, v), v["ambient_temperature"], v["medium_temperature"]
    dewy = dew(CALC_ID, v)
    wanted = dewy + v["dew_margin"]
    if wanted >= air:
        raise scope_error(
            CALC_ID,
            "the air is almost saturated.",
            "No thickness keeps the surface dry: dry the air or heat the jacket.",
        )
    if cold >= wanted:
        raise scope_error(CALC_ID, "the medium is not colder than the dew point.", "Nothing can condense.")
    k, surface = v["conductivity"], v["surface_coefficient"]
    length = k / surface * (wanted - cold) / (air - wanted)
    basic = length if inner is None else (outer_diameter(inner, 2.0 * length) - inner) / 2.0
    thickness = v["correction"] * basic * 1000.0
    result = performance(v, inner, [(rounded(thickness), k)], surface)
    return {
        "used_dew_point": dewy,
        "design_surface": wanted,
        "basic_thickness": basic * 1000.0,
        "thickness": thickness,
        "rounded_thickness": rounded(thickness),
        "heat_flux": result["flux"],
        "surface_temperature": result["surface"],
        **({} if inner is None else {"line_loss": result["line"]}),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Thickness of cold insulation against condensation (GB 50264)",
        version="1.0.0",
        summary=(
            "Thickness of one layer of cold insulation on a pipe or flat wall that keeps its surface 0.3 K above "
            "the dew point of the air, with the correction K for ageing, after GB 50264-2013."
        ),
        keywords=(
            "GB 50264 anti-condensation thickness",
            "cold insulation thickness dew point",
            "prevent sweating pipe insulation Chinese code",
            "防结露保冷厚度",
            "防结露绝热层厚度",
            "保冷厚度计算",
            "露点温度 保冷",
            "GB 50264 5.3.7",
            "冷水管防结露厚度",
            "保冷层表面结露",
        ),
        inputs=(
            BODY,
            PIPE,
            MEDIUM,
            AIR,
            DEW,
            HUMIDITY,
            LAMBDA,
            SURFACE_FIXED,
            CORRECTION_COLD,
            Param(
                "dew_margin",
                "Margin of the surface above the dew point.",
                unit="delta_degC",
                symbol="ΔT_d",
                hard_min=0.0,
                hard_max=10.0,
                default=0.3,
                default_reason="clause 5.9.1",
            ),
        ),
        outputs=(
            Output("used_dew_point", "Dew point of the air.", "degC", "T_dw"),
            Output("design_surface", "Temperature of the surface for which the thickness holds.", "degC", "T_sd"),
            Output("basic_thickness", "Thickness from the equation, before K.", "mm", "δ_0"),
            Output("thickness", "Thickness needed, with K.", "mm", "δ"),
            Output("rounded_thickness", "Next step of 10 mm.", "mm", "δ_r"),
            Output(
                "heat_flux",
                "Heat flow per outer area with the rounded thickness; negative when heat flows in.",
                "W/m**2",
                "Q",
            ),
            Output(
                "surface_temperature", "Temperature of the outer surface with the rounded thickness.", "degC", "T_s"
            ),
            Output("line_loss", "Heat flow per length of pipe with the rounded thickness.", "W/m", "q"),
        ),
        formulas=(
            "T_sd = T_d + ΔT_d",
            "pipe: D_1·ln(D_1/D_0) = 2·λ/α_s·(T_sd − T_0)/(T_a − T_sd), δ_0 = (D_1 − D_0)/2",
            "flat: δ_0 = λ/α_s·(T_sd − T_0)/(T_a − T_sd)",
            "δ = K·δ_0, δ_r = 10 mm·⌈δ/10 mm⌉",
            (
                "Q = (T_0 − T_a)/[D_1/(2·λ)·ln(D_1/D_0) + 1/α_s] or (T_0 − T_a)/(δ_r/λ + 1/α_s), T_s = T_a + Q/α_s, "
                "for δ_r"
            ),
        ),
        assumptions=(
            "Steady heat flow; the conductivity is that at the mean temperature of the insulation.",
            (
                "The air is still and the surface coefficient is the fixed one of the code, on the safe side for a "
                "surface in wind."
            ),
        ),
        limitations=(
            "Rain, spray and steam wet the surface whatever its temperature.",
            "Supports, valves and flanges are colder than the pipe between them and drip first.",
            "In stores and tunnels the humidity can be higher than outdoors: use the local value.",
            (
                "Relative humidity above 90 % asks for thicknesses that are often not practical: check the climate "
                "data first."
            ),
        ),
        sources=(SWEATING,),
        related=(
            "mechanical/H-5006",
            "mechanical/H-5010",
            "mechanical/H-5011",
            "mechanical/H-5015",
            "mechanical/P-804",
            "mechanical/H-5201",
        ),
        formula=_formula,
    )
)
