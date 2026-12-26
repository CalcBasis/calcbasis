"""mechanical/H-5006 — two layers against condensation to GB 50264."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import scope_error
from ._gb50264 import (
    AIR,
    BODY,
    CORRECTION_COLD,
    DEW,
    HUMIDITY,
    INTERFACE,
    LAMBDA_1,
    LAMBDA_2,
    MEDIUM,
    OUTER_LIMIT,
    PIPE,
    SURFACE_FIXED,
    bare_diameter,
    check_interface,
    dew,
    gb50264,
    outer_diameter,
    performance,
    rounded,
)

CALC_ID = "mechanical/H-5006"


SWEATING = gb50264(
    "Clauses 5.3.1, 5.3.8, 5.3.10, 5.6, 5.9.1 and 5.9.4",
    "Read for the equations of two layers against condensation, the surface 0.3 °C above the dew point, the surface "
    "coefficient 8.141 W/(m²·K), the correction K and the limit of the temperature between the layers.",
)


def _formula(v, ctx):
    inner, air, cold = bare_diameter(CALC_ID, v), v["ambient_temperature"], v["medium_temperature"]
    between, dewy = v["interface_temperature"], dew(CALC_ID, v)
    wanted = dewy + v["dew_margin"]
    if wanted >= air:
        raise scope_error(
            CALC_ID,
            "the air is almost saturated.",
            "No thickness keeps the surface dry: dry the air or heat the jacket.",
        )
    if not cold < between < wanted:
        raise scope_error(
            CALC_ID,
            "the interface does not lie between the medium and the dew point.",
            "Choose interface_temperature between them, or use one layer.",
        )
    k1, k2, surface = v["inner_conductivity"], v["outer_conductivity"], v["surface_coefficient"]
    given = surface * (air - wanted)
    thick1, thick2 = k1 * (between - cold) / given, k2 * (wanted - between) / given
    if inner is not None:
        outer = outer_diameter(inner, 2.0 * (thick1 + thick2))
        middle = inner * math.exp(2.0 * thick1 / outer)
        thick1, thick2 = (middle - inner) / 2.0, (outer - middle) / 2.0
    thick1, thick2 = (v["correction"] * 1000.0 * x for x in (thick1, thick2))
    layers = [(rounded(thick1), k1), (rounded(thick2), k2)]
    result = performance(v, inner, layers, surface)
    check_interface(CALC_ID, ctx, v, result["interface"])
    return {
        "used_dew_point": dewy,
        "design_surface": wanted,
        "inner_thickness": thick1,
        "outer_thickness": thick2,
        "total_thickness": thick1 + thick2,
        "rounded_inner": layers[0][0],
        "rounded_outer": layers[1][0],
        "heat_flux": result["flux"],
        "surface_temperature": result["surface"],
        "actual_interface": result["interface"],
        **({} if inner is None else {"line_loss": result["line"]}),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Two layers of cold insulation against condensation (GB 50264)",
        version="1.0.0",
        summary=(
            "Thickness of an inner and an outer layer of different cold insulation on a pipe or flat wall that "
            "keeps the surface 0.3 K above the dew point with a chosen temperature between the layers, after GB "
            "50264-2013."
        ),
        keywords=(
            "GB 50264 two layer cold insulation",
            "double layer cold insulation condensation",
            "cryogenic pipe two insulation materials",
            "双层防结露保冷厚度",
            "双层保冷",
            "深冷管道复合保冷",
            "不同材料双层防结露",
            "GB 50264 5.3.8",
            "保冷界面温度",
        ),
        inputs=(
            BODY,
            PIPE,
            MEDIUM,
            INTERFACE,
            AIR,
            DEW,
            HUMIDITY,
            LAMBDA_1,
            LAMBDA_2,
            SURFACE_FIXED,
            OUTER_LIMIT,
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
            Output("inner_thickness", "Thickness of the inner layer, with K.", "mm", "δ_1"),
            Output("outer_thickness", "Thickness of the outer layer, with K.", "mm", "δ_2"),
            Output("total_thickness", "Both layers.", "mm", "δ"),
            Output("rounded_inner", "Inner layer in steps of 10 mm.", "mm", "δ_1r"),
            Output("rounded_outer", "Outer layer in steps of 10 mm.", "mm", "δ_2r"),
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
            Output("actual_interface", "Temperature between the rounded layers.", "degC", "T_1r"),
        ),
        formulas=(
            "T_sd = T_d + ΔT_d",
            "pipe: D_2·ln(D_2/D_0) = 2/α_s·[λ_1·(T_1 − T_0) + λ_2·(T_sd − T_1)]/(T_a − T_sd)",
            "pipe: ln(D_1/D_0) = 2·λ_1/(D_2·α_s)·(T_1 − T_0)/(T_a − T_sd)",
            "pipe: δ_1 = K·(D_1 − D_0)/2, δ_2 = K·(D_2 − D_1)/2, δ = δ_1 + δ_2",
            "flat: δ_1 = K·λ_1/α_s·(T_1 − T_0)/(T_a − T_sd), δ_2 = K·λ_2/α_s·(T_sd − T_1)/(T_a − T_sd)",
            "T_s, Q, q and T_1r as in mechanical/H-5012 for the rounded layers",
            "T_1r ≥ 0.9·T_2",
        ),
        assumptions=(
            "Steady heat flow; the conductivity is that at the mean temperature of the insulation.",
            (
                "The air is still and the surface coefficient is the fixed one of the code, on the safe side for a "
                "surface in wind."
            ),
            "The layers touch without a resistance between them.",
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
            "mechanical/H-5004",
            "mechanical/H-5005",
            "mechanical/H-5012",
            "mechanical/H-5015",
        ),
        formula=_formula,
    )
)
