"""mechanical/M-2116 — thermal growth of a shaft between its bearings."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/M-2116"

GROWTH = Source(
    title="Thermal growth of a shaft against its housing",
    license_status="own_derivation",
    note="Shaft and housing grow by α·L·(t − t_0) each; the floating bearing has to take up the difference. If both "
    "bearings are fixed, the shaft and the bearing seats act as springs in series: F = ΔL/(L/(E·A) + 1/k).",
)


def _formula(v, ctx):
    span, start = v["bearing_span"], v["assembly_temperature"]
    shaft = v["shaft_expansion_coefficient"] * span * (v["shaft_temperature"] - start)
    housing = v["housing_expansion_coefficient"] * span * (v["housing_temperature"] - start)
    growth = shaft - housing
    out = {"relative_growth": growth, "shaft_growth": shaft, "housing_growth": housing}
    play = v["axial_play"]
    if play is not None:
        out["remaining_play"] = play - abs(growth)
        if out["remaining_play"] < 0.0:
            ctx.warn(
                "play_used_up",
                f"The shaft moves {abs(growth):.3g} mm against the housing, more than the {play:g} mm available; the "
                "bearings are then loaded axially.",
            )
    d, stiffness = v["shaft_diameter"], v["support_stiffness"]
    if stiffness is not None and d is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: support_stiffness needs shaft_diameter.",
            hint="Give the diameter of the shaft to get the force between two fixed bearings.",
        )
    if d is not None:
        if v["shaft_bore"] >= d:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the bore is not smaller than the shaft.",
                hint="Give shaft_bore below shaft_diameter, or leave it out.",
            )
        area = math.pi / 4.0 * (d**2 - v["shaft_bore"] ** 2)
        blocked = max(abs(growth) - (play or 0.0), 0.0)
        flexibility = span / (v["elastic_modulus"] * area) + (1e-3 / stiffness if stiffness is not None else 0.0)
        out["restraint_force"] = blocked / flexibility / 1e3
    return out


def _temperature(name: str, text: str, symbol: str, **extra) -> Param:
    return Param(name, text, unit="degC", symbol=symbol, hard_min=-200.0, hard_max=600.0, **extra)


def _alpha(name: str, text: str, symbol: str) -> Param:
    return Param(
        name,
        text,
        unit="1/K",
        symbol=symbol,
        hard_min=0.0,
        hard_max=1e-4,
        soft_min=5e-6,
        soft_max=3e-5,
        range_reason="structural metals lie between about 5e-6 and 3e-5 1/K",
    )


register(
    Calculation(
        id=CALC_ID,
        name="Shaft thermal growth and the play a floating bearing needs",
        version="1.0.0",
        summary=(
            "Difference in thermal growth between a shaft and its housing over the bearing span, the axial play left "
            "at the floating bearing, and the axial force that arises when both bearings are fixed."
        ),
        keywords=(
            "shaft thermal expansion",
            "floating bearing",
            "locating bearing",
            "axial play",
            "axial clearance",
            "thermal growth",
            "轴的热伸长",
            "热膨胀",
            "游动轴承",
            "游动端",
            "轴向游隙",
            "轴承游动量",
        ),
        inputs=(
            Param(
                "bearing_span",
                "Distance between the two bearings.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            _temperature("shaft_temperature", "Mean temperature of the shaft in operation.", "t_s"),
            _temperature("housing_temperature", "Mean temperature of the housing in operation.", "t_h"),
            _alpha("shaft_expansion_coefficient", "Linear expansion coefficient of the shaft.", "α_s"),
            _alpha("housing_expansion_coefficient", "Linear expansion coefficient of the housing.", "α_h"),
            _temperature(
                "assembly_temperature",
                "Temperature at which the bearings were set.",
                "t_0",
                default=20.0,
                default_reason="usual workshop temperature",
            ),
            Param(
                "axial_play",
                "Axial play of the floating bearing in the direction of the movement (optional).",
                unit="mm",
                symbol="s",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "shaft_diameter",
                "Diameter of the shaft (optional; gives the force when the shaft is held at both ends).",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shaft_bore",
                "Bore of a hollow shaft.",
                unit="mm",
                symbol="d_i",
                default=0.0,
                default_reason="solid shaft",
                hard_min=0.0,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity of the shaft.",
                unit="MPa",
                symbol="E",
                default=206000.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "support_stiffness",
                "Axial stiffness of both bearings and their seats in series (optional; rigid if left out).",
                unit="kN/mm",
                symbol="k",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("relative_growth", "Growth of the shaft minus growth of the housing.", "mm", "ΔL"),
            Output("remaining_play", "Play left at the floating bearing.", "mm", "s_r"),
            Output("restraint_force", "Axial force once the play is used up.", "kN", "F"),
            Output("shaft_growth", "Growth of the shaft over the span.", "mm", "ΔL_s"),
            Output("housing_growth", "Growth of the housing over the span.", "mm", "ΔL_h"),
        ),
        formulas=(
            "ΔL_s = α_s·L·(t_s − t_0)",
            "ΔL_h = α_h·L·(t_h − t_0)",
            "ΔL = ΔL_s − ΔL_h",
            "s_r = s − |ΔL|",
            "F = max(|ΔL| − s, 0)/[L/(E·A) + 1/k], A = π·(d² − d_i²)/4",
        ),
        assumptions=(
            "One mean temperature for the shaft and one for the housing over the whole span.",
            "The shaft has one diameter between the bearings; for a stepped shaft take the largest to be on the "
            "safe side.",
        ),
        limitations=(
            "During a cold start the shaft warms up faster than the housing; check that moment too.",
            "The change of radial clearance and of the preload of tapered or angular contact bearings is not covered.",
            "Without support_stiffness the force is an upper limit.",
        ),
        sources=(GROWTH,),
        related=("mechanical/M-1014", "mechanical/M-3007"),
        formula=_formula,
    )
)
