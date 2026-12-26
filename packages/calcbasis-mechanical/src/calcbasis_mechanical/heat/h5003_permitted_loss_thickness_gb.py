"""mechanical/H-5003 — thickness for the permitted loss to GB 50264."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._gb50264 import (
    AIR,
    BODY,
    CORRECTION,
    FLUX_LIMIT,
    LAMBDA,
    LINE_LIMIT,
    MEDIUM,
    PIPE,
    SURFACE,
    bare_diameter,
    check_correction,
    difference,
    flux_and_line,
    gb50264,
    outer_diameter,
    outer_diameter_line,
    performance,
    rounded,
    warn_hot_surface,
)

CALC_ID = "mechanical/H-5003"


PERMITTED = gb50264(
    "Clauses 5.2.1, 5.3.1, 5.3.3, 5.3.5, 5.4.3 and 5.5.1",
    "Read for the equations of one layer on cylinders and flat walls with a permitted loss per area or per length, and "
    "for the correction K of cold insulation.",
)


def _formula(v, ctx):
    inner, apart, factor = bare_diameter(CALC_ID, v), abs(difference(CALC_ID, v)), check_correction(CALC_ID, v)
    flux, line = flux_and_line(CALC_ID, v)
    k, surface = v["conductivity"], v["surface_coefficient"]
    out = {}
    if inner is None:
        thickness = max(k * (apart / flux - 1.0 / surface), 0.0) * 1000.0
    else:
        if flux is not None:
            outer = outer_diameter(inner, 2.0 * k * (apart / flux - 1.0 / surface))
        else:
            outer = outer_diameter_line(inner, 2.0 * math.pi * k * apart / line, 2.0 * k / surface)
        out["outer_diameter"] = outer * 1000.0
        thickness = (outer - inner) / 2.0 * 1000.0
    if thickness == 0.0:
        ctx.warn("none_needed", "The bare surface already keeps the permitted loss with this surface coefficient.")
    out["thickness"] = factor * thickness
    out["rounded_thickness"] = rounded(factor * thickness)
    result = performance(v, inner, [(out["rounded_thickness"], k)], surface)
    if v["medium_temperature"] > v["ambient_temperature"]:
        warn_hot_surface(ctx, result["surface"], v["ambient_temperature"])
    out["heat_flux"], out["surface_temperature"] = result["flux"], result["surface"]
    if inner is not None:
        out["line_loss"] = result["line"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thickness of insulation for the permitted heat or cold loss (GB 50264)",
        version="1.0.0",
        summary=(
            "Thickness of one layer of insulation on a pipe or a flat wall that keeps the heat or cold loss at "
            "the permitted value per outer area or per metre of pipe, after GB 50264-2013."
        ),
        keywords=(
            "GB 50264 permitted heat loss thickness",
            "maximum allowable heat loss insulation thickness",
            "cold loss insulation thickness",
            "最大允许热损失 绝热层厚度",
            "最大允许冷损失 保冷厚度",
            "允许热损失下保温厚度",
            "单层绝热厚度",
            "GB 50264 5.3.3",
            "每米管道允许热损失",
        ),
        inputs=(
            BODY,
            PIPE,
            MEDIUM,
            AIR,
            LAMBDA,
            SURFACE,
            FLUX_LIMIT,
            LINE_LIMIT,
            CORRECTION,
        ),
        outputs=(
            Output("outer_diameter", "Outer diameter from the equation, before K.", "mm", "D_1"),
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
            "pipe: D_1·ln(D_1/D_0) = 2·λ·(|T_0 − T_a|/Q_m − 1/α_s)",
            "pipe: ln(D_1/D_0) = 2·π·λ·|T_0 − T_a|/q_m − 2·λ/(D_1·α_s)",
            "pipe: δ = K·(D_1 − D_0)/2",
            "flat: δ = K·λ·(|T_0 − T_a|/Q_m − 1/α_s)",
            "δ_r = 10 mm·⌈δ/10 mm⌉",
            (
                "Q = (T_0 − T_a)/[D_1/(2·λ)·ln(D_1/D_0) + 1/α_s] or (T_0 − T_a)/(δ_r/λ + 1/α_s), T_s = T_a + Q/α_s, q "
                "= π·D_1·Q, for δ_r"
            ),
        ),
        assumptions=(
            "Steady heat flow; the conductivity is that at the mean temperature of the insulation.",
            "The surface coefficient is the same all round and does not change with the thickness.",
        ),
        limitations=(
            (
                "Annex B of the code gives the permitted losses of hot insulation as the values per outer area; they "
                "are not built in here."
            ),
            (
                "Check cold insulation against condensation as well, mechanical/H-5005, and hot insulation against "
                "the surface temperature."
            ),
            ("GB/T 4272-2024 and GB/T 8175-2025 are newer than this code and were not read: check their limits too."),
            "The results behind the thickness hold for new insulation, without the ageing that K covers.",
        ),
        sources=(PERMITTED,),
        related=(
            "mechanical/H-5001",
            "mechanical/H-5004",
            "mechanical/H-5005",
            "mechanical/H-5011",
            "mechanical/P-805",
        ),
        formula=_formula,
    )
)
