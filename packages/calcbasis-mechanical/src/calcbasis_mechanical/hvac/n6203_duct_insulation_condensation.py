"""mechanical/N-6203 — insulation a cold duct needs so that it does not sweat."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import own

CALC_ID = "mechanical/N-6203"


def _formula(v, ctx):
    ambient, duct = v["ambient_temperature"], v["duct_temperature"]
    dew = v["dew_point"]
    difference = ambient - duct
    if dew > ambient:
        raise CalcError(
            "out_of_scope",
            "The dew point is above the temperature of the room, which no moist air reaches.",
            hint="Give a dew point below the temperature of the room; at saturation the two are equal.",
        )
    if duct >= dew:
        ctx.warn(
            "no_condensation",
            "The duct itself is above the dew point, so it cannot sweat whatever the insulation is. Only the energy code then decides the thickness.",
        )
    target = ambient - dew - v["margin"]
    out = {"total_difference": difference}
    if difference <= 0.0:
        raise CalcError(
            "out_of_scope",
            "The duct is not colder than the room, so nothing can condense on it.",
            hint="This calculation is for a cold duct. For a hot one use the surface temperature of heat/H-5003.",
        )
    if target <= 0.0:
        raise CalcError(
            "out_of_scope",
            "The dew point of the room is already at or above the surface the duct could reach, so no thickness keeps the surface dry.",
            hint="Lower the humidity of the room, or accept condensation and drain it; the margin can also be reduced.",
        )
    required = v["conductivity"] / v["surface_coefficient"] * (difference / target - 1.0)
    required = max(required, 0.0)
    out["required_thickness"] = required * 1000.0
    out["heat_gain_required"] = difference / (required / v["conductivity"] + 1.0 / v["surface_coefficient"])
    if v["thickness"] is not None:
        thickness = v["thickness"] / 1000.0
        resistance = thickness / v["conductivity"]
        flux = difference / (resistance + 1.0 / v["surface_coefficient"])
        surface = ambient - flux / v["surface_coefficient"]
        out["resistance"] = resistance
        out["heat_gain"] = flux
        out["surface_temperature"] = surface
        out["dew_point_margin"] = surface - dew
        if surface < dew:
            ctx.warn(
                "condensation",
                "The surface comes out below the dew point of the room, so it sweats. More insulation is needed.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Insulation of a cold duct: surface temperature, condensation and the thickness that is needed",
        version="1.0.0",
        summary=(
            "Insulation a cold duct or pipe needs so that its surface stays above the dew point of the room: the "
            "surface temperature that a thickness gives, the thickness that just keeps the surface dry, and the "
            "heat the duct takes up at that thickness."
        ),
        keywords=(
            "duct insulation thickness",
            "surface condensation",
            "dew point of the surface",
            "cold duct sweating",
            "anti condensation insulation",
            "风管保温厚度",
            "表面结露",
            "露点温度",
            "冷风管",
            "防结露",
        ),
        inputs=(
            Param(
                "duct_temperature",
                "Temperature of the air inside the duct, or of the surface of the pipe.",
                unit="degC",
                symbol="t_d",
                hard_min=-60.0,
                hard_max=40.0,
            ),
            Param(
                "ambient_temperature",
                "Temperature of the room the duct runs through.",
                unit="degC",
                symbol="t_a",
                hard_min=-20.0,
                hard_max=60.0,
                default=26.0,
                default_reason="a room in summer",
            ),
            Param(
                "dew_point",
                "Dew point of the room. Work it out from its temperature and humidity with mechanical/D-1004 or read it off a chart.",
                unit="degC",
                symbol="t_dp",
                hard_min=-40.0,
                hard_max=45.0,
                default=22.0,
                default_reason="26 degrees and about eighty per cent, which is a humid summer day",
            ),
            Param(
                "conductivity",
                "Thermal conductivity of the insulation at the mean temperature it works at.",
                unit="W/(m*K)",
                symbol="λ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                default=0.034,
                default_reason="rubber foam or glass wool of a usual density",
            ),
            Param(
                "surface_coefficient",
                "Heat transfer coefficient of the outer surface, the film and the radiation together. 8 to 9 for a still room, more where air moves.",
                unit="W/(m**2*K)",
                symbol="α",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
                default=8.7,
                default_reason="a surface in a still room",
            ),
            Param(
                "thickness",
                "Thickness of the insulation that is to be checked. Leave it out to look only for the thickness that is needed.",
                unit="mm",
                symbol="δ",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "margin",
                "Margin the surface is to stay above the dew point by.",
                unit="K",
                symbol="Δt",
                hard_min=0.0,
                hard_max=20.0,
                default=1.0,
                default_reason="one kelvin, so that a small change does not wet the surface",
            ),
        ),
        outputs=(
            Output(
                "required_thickness",
                "Thickness that keeps the surface at the dew point plus the margin.",
                "mm",
                "δ_min",
            ),
            Output(
                "surface_temperature",
                "Temperature the outer surface reaches with the thickness that was given.",
                "degC",
                "t_s",
            ),
            Output(
                "dew_point_margin",
                "How far that surface is above the dew point. A negative number means it sweats.",
                "K",
                "Δt_s",
            ),
            Output(
                "heat_gain",
                "Heat the duct takes up for every square metre, with the thickness that was given.",
                "W/m**2",
                "q",
            ),
            Output("heat_gain_required", "Heat it takes up at the thickness that is needed.", "W/m**2", "q_min"),
            Output("resistance", "Thermal resistance of the insulation that was given.", "m**2*K/W", "R"),
            Output("total_difference", "Difference between the room and the duct.", "K", "ΔT"),
        ),
        formulas=(
            "q = (t_a − t_d)/(δ/λ + 1/α)",
            "t_s = t_a − q/α",
            "surface at the dew point: δ_min = (λ/α)·[(t_a − t_d)/(t_a − t_dp − Δt) − 1]",
        ),
        assumptions=(
            (
                "The duct is treated as a flat wall, so the area of the outer surface is the same as the area of the "
                "duct."
            ),
            (
                "The air inside the duct keeps the inner face of the insulation at the temperature of the duct, which "
                "is near enough for a cold duct with a metal wall."
            ),
            (
                "The outer coefficient covers both the film and the radiation, and it does not change with the "
                "thickness."
            ),
            "The insulation is dry and its conductivity does not change over the thickness.",
        ),
        limitations=(
            (
                "A pipe of small diameter is not a flat wall. Below about a hundred millimetres of diameter the flat "
                "answer asks for more insulation than the round one needs, and the round form of the equation should "
                "be used."
            ),
            (
                "Vapour that gets into the insulation from the room wets it and raises its conductivity, which this "
                "does not cover. A vapour barrier is what stops that, and it matters more than the last millimetre of "
                "thickness."
            ),
            (
                "The dew point has to be the one of the air that actually reaches the surface. In a plenum above a "
                "ceiling that can be more humid than the room below."
            ),
            (
                "The thickness that comes out is the one against condensation only. The thickness the energy code "
                "asks for is usually larger, and the larger of the two is the one to build."
            ),
        ),
        sources=(
            own(
                "Insulation against condensation on a cold surface",
                "The heat passes through the insulation and the outer film in series, so the surface temperature follows from the two resistances. Setting it at the dew point and solving for the thickness gives the thickness that is needed.",
            ),
        ),
        related=(
            "mechanical/Q-3105",
            "mechanical/H-5003",
            "mechanical/N-6201",
            "mechanical/D-1004",
        ),
        formula=_formula,
    )
)
