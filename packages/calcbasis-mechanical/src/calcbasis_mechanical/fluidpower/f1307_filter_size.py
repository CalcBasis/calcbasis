"""mechanical/F-1307 — size of a hydraulic filter and its bypass in the cold."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._oil import positive
from .f1306_filter_pressure_drop import MP_FILTRI

ALLOWED = {"suction": 0.08, "return": 0.5, "return_suction": 0.9}
"""Largest drop of the clean filter in bar, the middle or the safe end of the range MP Filtri gives."""

CALC_ID = "mechanical/F-1307"


def _formula(v, ctx):
    allowed = v["allowed_drop"] if v["allowed_drop"] is not None else ALLOWED.get(v["filter_type"])
    if allowed is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: for a pressure filter the allowed drop of the clean filter is needed.",
            hint="allowed_drop from the catalogue of the filter; 1 to 1.5 bar is common.",
        )
    flow, thick = v["flow"], v["kinematic_viscosity"] / v["reference_viscosity"]
    # the housing curve grows with the square of the flow
    housing = v["housing_drop"] * (flow / v["housing_flow"]) ** 2 * v["density"] / v["reference_density"]
    if housing >= allowed:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the empty housing alone takes {housing:.3g} bar, more than the {allowed:.3g} bar allowed. No "
            "result is returned.",
            hint="Take a larger housing.",
        )
    out = {
        "allowed_drop_used": allowed,
        "housing_drop_at_flow": housing,
        "largest_element_factor": 1000.0 * (allowed - housing) / (flow * thick),
    }
    factor = v["element_factor"]
    if factor is not None:
        element = factor * flow * thick / 1000.0
        total = housing + element
        out["total_drop"] = total
        out["used_share"] = total / allowed
        linear, square = element / flow, housing / flow**2
        out["largest_flow"] = 2.0 * allowed / (linear + math.sqrt(linear**2 + 4.0 * square * allowed))
        if total > allowed * (1.0 + 1e-9):
            ctx.warn(
                "filter_too_small", "The clean filter takes more than allowed: take a longer element or a larger one."
            )
        opening = v["bypass_pressure"]
        if opening is not None:
            if opening <= housing:
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: the bypass would open from the drop of the empty housing alone. No result is returned.",
                    hint="Check bypass_pressure and housing_drop.",
                )
            out["bypass_viscosity"] = v["reference_viscosity"] * 1000.0 * (opening - housing) / (factor * flow)
            out["reserve_for_dirt"] = opening - total
            cold = v["cold_viscosity"]
            if cold is not None and cold > out["bypass_viscosity"]:
                ctx.warn(
                    "bypass_open_in_the_cold", "In the cold the bypass opens and the oil goes unfiltered to the system."
                )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic filter size: largest element factor, flow limit and bypass in the cold",
        version="1.0.0",
        summary=(
            "What a filter element may take at most so that the clean filter stays within the allowed pressure "
            "difference, the largest flow of a chosen element, and the viscosity above which the bypass valve "
            "opens at a cold start."
        ),
        keywords=(
            "hydraulic filter sizing",
            "filter element selection flow",
            "bypass valve filter cold start",
            "return filter size",
            "clean filter allowed drop",
            "过滤器选型",
            "回油过滤器 选型",
            "滤芯 规格 选择",
            "旁通阀 冷启动 过滤器",
            "过滤器 通流能力",
        ),
        inputs=(
            Param(
                "filter_type",
                "suction, return, return_suction or pressure; sets the drop the clean filter may take.",
                kind="choice",
                choices=("suction", "return", "return_suction", "pressure"),
                required=False,
                default="return",
                default_reason="most common place",
            ),
            positive(
                "allowed_drop",
                "Largest drop of the clean filter, if you do not want the preset one.",
                "bar",
                "Δp_a",
                required=False,
            ),
            positive(
                "flow",
                "Largest flow through the filter; with cylinders the return flow can be above the pump flow.",
                "L/min",
                "Q",
            ),
            positive("kinematic_viscosity", "Kinematic viscosity of the oil at work.", "mm**2/s", "ν"),
            Param(
                "housing_drop",
                "Drop of the empty housing at the flow below, from its curve.",
                unit="bar",
                symbol="Δp_h0",
                hard_min=0.0,
            ),
            positive("housing_flow", "Flow at which the drop of the housing was read.", "L/min", "Q_h"),
            positive(
                "element_factor",
                "Factor of the chosen element (Y at MP Filtri), if you have one in mind. Write it as 2 mbar/(L/min).",
                "mbar/(L/min)",
                "Y",
                required=False,
            ),
            positive(
                "bypass_pressure", "Pressure difference at which the bypass valve opens.", "bar", "Δp_b", required=False
            ),
            positive("cold_viscosity", "Viscosity at the coldest start.", "mm**2/s", "ν_c", required=False),
            positive(
                "reference_viscosity",
                "Viscosity for which the factor of the element holds.",
                "mm**2/s",
                "ν_0",
                required=False,
                default=30.0,
                default_reason="usual in filter catalogues",
            ),
            positive(
                "density",
                "Density of the oil.",
                "kg/m**3",
                "ρ",
                required=False,
                default=860.0,
                default_reason="mineral oil, as in the curves",
            ),
            positive(
                "reference_density",
                "Density for which the curve of the housing holds.",
                "kg/m**3",
                "ρ_0",
                required=False,
                default=860.0,
                default_reason="MP Filtri, after ISO 3968",
            ),
        ),
        outputs=(
            Output("allowed_drop_used", "Drop allowed for the clean filter.", "bar", "Δp_all"),
            Output("largest_element_factor", "Largest factor the element may have.", "mbar/(L/min)", "Y_max"),
            Output("housing_drop_at_flow", "Drop of the housing at your flow.", "bar", "Δp_h"),
            Output("total_drop", "Drop of the clean filter with the chosen element.", "bar", "Δp"),
            Output("used_share", "Total drop over the allowed one.", "1", "x"),
            Output("largest_flow", "Flow at which the chosen element reaches the allowed drop.", "L/min", "Q_max"),
            Output("bypass_viscosity", "Viscosity above which the bypass opens at this flow.", "mm**2/s", "ν_b"),
            Output("reserve_for_dirt", "Rise the element may take from dirt before the bypass opens.", "bar", "Δp_d"),
        ),
        formulas=(
            "Δp_h = Δp_h0·(Q/Q_h)²·ρ/ρ_0",
            "Y_max = (Δp_all − Δp_h)·ν_0/(Q·ν)",
            "Δp = Δp_h + Y·Q·ν/ν_0, x = Δp/Δp_all",
            "Q_max = 2·Δp_all/[a + √(a² + 4·b·Δp_all)], a = Y·ν/ν_0, b = Δp_h/Q²",
            "ν_b = ν_0·(Δp_b − Δp_h)/(Y·Q)",
            "Δp_d = Δp_b − Δp",
        ),
        assumptions=(
            ("The drop of the housing grows with the square of the flow, that of the element with flow and viscosity."),
        ),
        limitations=(
            (
                "The preset drops are 0.08 bar for suction, 0.5 bar for return and 0.9 bar for return-suction "
                "filters. A pressure filter needs a value of its own."
            ),
            ("Fineness and dirt capacity are chosen first: see mechanical/F-1305 and mechanical/F-1308."),
        ),
        sources=(MP_FILTRI,),
        related=(
            "mechanical/F-1306",
            "mechanical/F-1305",
            "mechanical/F-1308",
            "mechanical/F-1107",
        ),
        formula=_formula,
    )
)
