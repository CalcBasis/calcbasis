"""mechanical/D-1205 — boiling point rise by the static head of the liquid."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BALANCE, BOILING_POINT_RISE, IF97, G, boiling_temperature, positive, share

CALC_ID = "mechanical/D-1205"


def _formula(v, ctx):
    surface = boiling_temperature(CALC_ID, v["absolute_pressure"])
    column = v["liquid_density"] * (1.0 - v["vapor_share"]) * G * v["liquid_depth"] / 1000.0
    middle = v["absolute_pressure"] + 0.5 * column
    bottom = v["absolute_pressure"] + column
    out = {
        "surface_temperature": surface + v["boiling_point_rise"],
        "middle_temperature": boiling_temperature(CALC_ID, middle) + v["boiling_point_rise"],
        "bottom_temperature": boiling_temperature(CALC_ID, bottom) + v["boiling_point_rise"],
        "middle_pressure": middle,
        "bottom_pressure": bottom,
    }
    out["mean_rise"] = out["middle_temperature"] - out["surface_temperature"]
    out["bottom_rise"] = out["bottom_temperature"] - out["surface_temperature"]
    if v["heating_temperature"] is not None:
        clear = v["heating_temperature"] - out["surface_temperature"]
        if clear <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the heating medium is not hotter than the boiling surface.",
                hint="Check the temperature of the steam and the pressure in the vapour space.",
            )
        out["mean_difference"] = v["heating_temperature"] - out["middle_temperature"]
        out["lost_share"] = out["mean_rise"] / clear
        if out["mean_difference"] <= 0.0:
            ctx.warn("no_driving_force", "At mid-depth the liquid boils hotter than the heating medium.")
        elif out["lost_share"] > 0.2:
            ctx.warn("large_loss", "The static head takes more than a fifth of the temperature difference.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Boiling point rise by the static head",
        version="1.0.0",
        summary=(
            "Boiling temperature at mid-depth and at the bottom of a boiling liquid. The weight of the liquid "
            "raises the pressure and the boiling point, most of all under vacuum, and takes away temperature "
            "difference in an evaporator."
        ),
        keywords=(
            "static head evaporator",
            "hydrostatic head boiling point",
            "submergence boiling suppression",
            "temperature loss evaporator",
            "vacuum evaporator liquid level",
            "静压沸点升高",
            "液柱静压",
            "温差损失",
            "真空蒸发液位",
            "沸腾液柱",
        ),
        inputs=(
            positive("absolute_pressure", "Absolute pressure in the vapour space.", "kPa", "p_0"),
            positive(
                "liquid_depth",
                "Depth of the boiling liquid, for tubes the height from the lower end to the surface.",
                "m",
                "H",
            ),
            positive("liquid_density", "Density of the liquid without bubbles.", "kg/m**3", "ρ"),
            share(
                "vapor_share",
                "Volume share of bubbles in the boiling liquid.",
                "ε",
                required=False,
                default=0.0,
                default_reason="liquid without bubbles, the safe side",
            ),
            BOILING_POINT_RISE,
            Param(
                "heating_temperature",
                "Temperature of the heating steam, to see how much of the difference is lost.",
                unit="degC",
                symbol="t_h",
                required=False,
                hard_min=0.0,
                hard_max=350.0,
            ),
        ),
        outputs=(
            Output("surface_temperature", "Boiling temperature at the surface.", "degC", "t_1"),
            Output("middle_temperature", "Boiling temperature at mid-depth.", "degC", "t_m"),
            Output("bottom_temperature", "Boiling temperature at the bottom.", "degC", "t_b"),
            Output("mean_rise", "Rise at mid-depth over the surface.", "delta_degC", "Δt_m"),
            Output("bottom_rise", "Rise at the bottom over the surface.", "delta_degC", "Δt_h"),
            Output("middle_pressure", "Absolute pressure at mid-depth.", "kPa", "p_m"),
            Output("bottom_pressure", "Absolute pressure at the bottom.", "kPa", "p_b"),
            Output("mean_difference", "Temperature difference left at mid-depth.", "delta_degC", "Δt_e"),
            Output("lost_share", "Share of the difference taken by the static head.", "1", "x_h"),
        ),
        formulas=(
            "p_b = p_0 + ρ·(1 − ε)·9.80665·H/1000, p_m = (p_0 + p_b)/2",
            "t_1 = t_sat(p_0) + Δt_b",
            "t_m = t_sat(p_m) + Δt_b, t_b = t_sat(p_b) + Δt_b",
            "Δt_m = t_m − t_1, Δt_h = t_b − t_1",
            "Δt_e = t_h − t_m, x_h = Δt_m/(t_h − t_1)",
        ),
        assumptions=(("The liquid is at rest. The rise of the solution over water is the same at every depth."),),
        limitations=(
            (
                "In tubes with strong circulation the liquid boils only near the top, and the effect on the mean "
                "difference is smaller."
            ),
        ),
        sources=(
            BALANCE,
            IF97,
        ),
        related=(
            "mechanical/D-1203",
            "mechanical/D-1204",
            "mechanical/D-2001",
        ),
        formula=_formula,
    )
)
