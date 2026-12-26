"""mechanical/H-5007 — thickness for a surface temperature to GB 50264."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import scope_error, temperature
from ._gb50264 import (
    AIR,
    BODY,
    LAMBDA,
    MEDIUM,
    PIPE,
    SURFACE_FIXED,
    bare_diameter,
    gb50264,
    outer_diameter,
    performance,
    rounded,
)

CALC_ID = "mechanical/H-5007"


TOUCH = gb50264(
    "Clauses 5.1.2, 5.3.11, 5.3.12, 5.8.2 and 5.8.4",
    "Read for the equations of the surface temperature method, the 60 °C of burn protection and the surface "
    "coefficient 8.141 W/(m²·K) that goes with it.",
)


def _formula(v, ctx):
    inner, air, hot, wanted = (
        bare_diameter(CALC_ID, v),
        v["ambient_temperature"],
        v["medium_temperature"],
        v["surface_limit"],
    )
    if wanted <= air:
        raise scope_error(CALC_ID, "the surface cannot be colder than the air.", "Raise surface_limit.")
    if hot <= wanted:
        raise scope_error(CALC_ID, "the medium is not hotter than the limit.", "No insulation is needed.")
    k, surface = v["conductivity"], v["surface_coefficient"]
    length = k / surface * (hot - wanted) / (wanted - air)
    out = {}
    if inner is None:
        thickness = length * 1000.0
    else:
        outer = outer_diameter(inner, 2.0 * length)
        out["outer_diameter"] = outer * 1000.0
        thickness = (outer - inner) / 2.0 * 1000.0
    result = performance(v, inner, [(rounded(thickness), k)], surface)
    if wanted > 60.0:
        ctx.warn("burns", "Above 60 °C the surface does not protect people against burns, clause 5.1.2.")
    out |= {
        "thickness": thickness,
        "rounded_thickness": rounded(thickness),
        "heat_flux": result["flux"],
        "surface_temperature": result["surface"],
    }
    if inner is not None:
        out["line_loss"] = result["line"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thickness of hot insulation for a surface temperature or burn protection (GB 50264)",
        version="1.0.0",
        summary=(
            "Thickness of hot insulation on a pipe or flat wall that keeps its surface at a given temperature, 60 "
            "°C for the protection of people against burns, after GB 50264-2013."
        ),
        keywords=(
            "GB 50264 burn protection thickness",
            "surface temperature method insulation",
            "personnel protection insulation Chinese code",
            "表面温度法保温厚度",
            "防烫伤保温厚度",
            "外表面温度60℃",
            "保温层外表面温度 厚度",
            "GB 50264 5.3.11",
            "防烫伤 绝热",
        ),
        inputs=(
            BODY,
            PIPE,
            MEDIUM,
            AIR,
            LAMBDA,
            SURFACE_FIXED,
            temperature(
                "surface_limit",
                "Temperature that the surface has to keep.",
                "T_sd",
                default=60.0,
                default_reason="clause 5.1.2, burn protection",
            ),
        ),
        outputs=(
            Output("outer_diameter", "Outer diameter from the equation.", "mm", "D_1"),
            Output("thickness", "Thickness needed.", "mm", "δ"),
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
            "pipe: D_1·ln(D_1/D_0) = 2·λ/α_s·(T_0 − T_sd)/(T_sd − T_a), δ = (D_1 − D_0)/2",
            "flat: δ = λ/α_s·(T_0 − T_sd)/(T_sd − T_a)",
            "δ_r = 10 mm·⌈δ/10 mm⌉",
            (
                "Q = (T_0 − T_a)/[D_1/(2·λ)·ln(D_1/D_0) + 1/α_s] or (T_0 − T_a)/(δ_r/λ + 1/α_s), T_s = T_a + Q/α_s, "
                "for δ_r"
            ),
        ),
        assumptions=(
            "Steady heat flow; the conductivity is that at the mean temperature of the insulation.",
            "The surface coefficient is the same all round and does not change with the thickness.",
        ),
        limitations=(
            "For burn protection take the mean air temperature of the warmest month.",
            (
                "60 °C is the limit of the code for the jacket. A bare metal jacket at 60 °C can burn within seconds: "
                "see mechanical/H-5302 for the limits by material and time."
            ),
            (
                "Insulation that has to save heat as well needs the economic thickness, mechanical/H-5001, and its "
                "lower surface temperature."
            ),
            ("GB/T 4272-2024 and GB/T 8175-2025 are newer than this code and were not read: check their limits too."),
        ),
        sources=(TOUCH,),
        related=(
            "mechanical/H-5001",
            "mechanical/H-5012",
            "mechanical/H-5013",
            "mechanical/H-5302",
            "mechanical/P-803",
        ),
        formula=_formula,
    )
)
