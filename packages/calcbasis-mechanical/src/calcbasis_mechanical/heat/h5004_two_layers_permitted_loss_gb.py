"""mechanical/H-5004 — two layers for the permitted loss to GB 50264."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import scope_error
from ._gb50264 import (
    AIR,
    BODY,
    CORRECTION,
    FLUX_LIMIT,
    INTERFACE,
    LAMBDA_1,
    LAMBDA_2,
    LINE_LIMIT,
    MEDIUM,
    OUTER_LIMIT,
    PIPE,
    SURFACE,
    bare_diameter,
    check_correction,
    check_interface,
    difference,
    flux_and_line,
    gb50264,
    outer_diameter,
    outer_diameter_line,
    performance,
    rounded,
    warn_hot_surface,
)

CALC_ID = "mechanical/H-5004"


LAYERS = gb50264(
    "Clauses 5.3.1, 5.3.4, 5.3.6, 5.4.3, 5.6.1 to 5.6.3 and 6.2.4",
    "Read for the equations of two layers of different materials on cylinders and flat walls, for the temperature "
    "between them and for its limit of 0.9 of the recommended temperature of the outer material.",
)


def _formula(v, ctx):
    inner, whole, factor = bare_diameter(CALC_ID, v), difference(CALC_ID, v), check_correction(CALC_ID, v)
    flux, line = flux_and_line(CALC_ID, v)
    k1, k2, surface = v["inner_conductivity"], v["outer_conductivity"], v["surface_coefficient"]
    first, second = v["medium_temperature"] - v["interface_temperature"], v["interface_temperature"]
    second -= v["ambient_temperature"]
    if first * whole <= 0.0 or second * whole <= 0.0:
        raise scope_error(
            CALC_ID, "the interface does not lie between medium and air.", "Choose interface_temperature between them."
        )
    first, second = abs(first), abs(second)
    if inner is None:
        thick1, thick2 = k1 * first / flux, k2 * (second / flux - 1.0 / surface)
    else:
        joint = k1 * first + k2 * second
        if flux is not None:
            outer = outer_diameter(inner, 2.0 * (joint / flux - k2 / surface))
            exponent = 2.0 * k1 / outer * first / flux
        else:
            outer = outer_diameter_line(inner, 2.0 * math.pi * joint / line, 2.0 * k2 / surface)
            exponent = 2.0 * math.pi * k1 * first / line
        middle = inner * math.exp(min(exponent, 50.0))
        thick1, thick2 = (middle - inner) / 2.0, (outer - middle) / 2.0
    if thick2 <= 0.0:
        raise scope_error(
            CALC_ID,
            "the surface coefficient alone lets less through than permitted: no outer layer is left.",
            "Choose an interface further from the temperature of the air, or use one layer.",
        )
    thick1, thick2 = factor * thick1 * 1000.0, factor * thick2 * 1000.0
    layers = [(rounded(thick1), k1), (rounded(thick2), k2)]
    result = performance(v, inner, layers, surface)
    check_interface(CALC_ID, ctx, v, result["interface"])
    if whole > 0.0:
        warn_hot_surface(ctx, result["surface"], v["ambient_temperature"])
    return {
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
        name="Two layers of different insulation for the permitted loss (GB 50264)",
        version="1.0.0",
        summary=(
            "Thickness of an inner and an outer layer of different materials on a pipe or flat wall for the "
            "permitted heat or cold loss and a chosen temperature between them, with the check of the outer "
            "material, after GB 50264-2013."
        ),
        keywords=(
            "GB 50264 two layer insulation",
            "composite insulation interface temperature",
            "double layer insulation thickness",
            "双层绝热层厚度",
            "不同材料双层保温",
            "复合保温 界面温度",
            "双层保冷厚度",
            "内外层界面处温度",
            "GB 50264 5.3.4",
        ),
        inputs=(
            BODY,
            PIPE,
            MEDIUM,
            INTERFACE,
            AIR,
            LAMBDA_1,
            LAMBDA_2,
            SURFACE,
            FLUX_LIMIT,
            LINE_LIMIT,
            OUTER_LIMIT,
            CORRECTION,
        ),
        outputs=(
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
            (
                "pipe: D_2·ln(D_2/D_0) = 2·{[λ_1·|T_0 − T_1| + λ_2·|T_1 − T_a|]/Q_m − λ_2/α_s}, ln(D_1/D_0) = "
                "2·λ_1/D_2·|T_0 − T_1|/Q_m"
            ),
            (
                "pipe: ln(D_2/D_0) = 2·π·[λ_1·|T_0 − T_1| + λ_2·|T_1 − T_a|]/q_m − 2·λ_2/(D_2·α_s), ln(D_1/D_0) = "
                "2·π·λ_1·|T_0 − T_1|/q_m"
            ),
            "pipe: δ_1 = K·(D_1 − D_0)/2, δ_2 = K·(D_2 − D_1)/2, δ = δ_1 + δ_2",
            "flat: δ_1 = K·λ_1·|T_0 − T_1|/Q_m, δ_2 = K·λ_2·(|T_1 − T_a|/Q_m − 1/α_s)",
            (
                "Q = (T_0 − T_a)/[D_2/(2·λ_1)·ln(D_1/D_0) + D_2/(2·λ_2)·ln(D_2/D_1) + 1/α_s], T_s = T_a + Q/α_s, for "
                "the rounded layers"
            ),
            "T_1r = [λ_1·T_0·ln(D_2/D_1) + λ_2·T_s·ln(D_1/D_0)]/[λ_1·ln(D_2/D_1) + λ_2·ln(D_1/D_0)]",
            "hot: T_1r ≤ 0.9·T_2; cold: T_1r ≥ 0.9·T_2",
        ),
        assumptions=(
            "Steady heat flow; the conductivity is that at the mean temperature of the insulation.",
            "The surface coefficient is the same all round and does not change with the thickness.",
            "The layers touch without a resistance between them.",
        ),
        limitations=(
            (
                "The conductivities belong to the mean temperature of each layer: (T_0 + T_1)/2 and (T_1 + T_s)/2. "
                "Repeat when the results move them."
            ),
            "Temperatures are in °C, as the code sets the factor 0.9 on them.",
            (
                "A cold line that is flushed with a hot medium has to pass the check with the upper limit of the "
                "materials too."
            ),
            ("GB/T 4272-2024 and GB/T 8175-2025 are newer than this code and were not read: check their limits too."),
        ),
        sources=(LAYERS,),
        related=(
            "mechanical/H-5003",
            "mechanical/H-5006",
            "mechanical/H-5012",
            "mechanical/H-5106",
            "mechanical/H-1002",
        ),
        formula=_formula,
    )
)
