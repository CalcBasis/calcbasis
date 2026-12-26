"""mechanical/N-8410 — heat a solar heating system loses from its pipes and tank."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GB_50495_LOSS

CALC_ID = "mechanical/N-8410"


def _formula(v, ctx):
    outer, inner = v["pipe_outer"], v["pipe_inner"]
    if outer <= inner:
        raise CalcError(
            "out_of_scope",
            "The insulation of the pipe has to be thicker than nothing, so its outer diameter has to be larger "
            "than its inner one.",
            hint="Give an outer diameter above the inner one.",
        )
    conductivity, coefficient = v["conductivity"], v["surface_coefficient"]
    difference = v["water_temperature"] - v["air_temperature"]
    pipe_resistance = outer / (2.0 * conductivity) * math.log(outer / inner) + 1.0 / coefficient
    tank_resistance = v["tank_thickness"] / conductivity + 1.0 / coefficient
    pipe_flux = difference / pipe_resistance
    tank_flux = difference / tank_resistance
    pipe_loss = pipe_flux * v["pipe_area"]
    tank_loss = tank_flux * v["tank_area"]
    collected = v["irradiance"] * v["collector_area"] * v["collector_efficiency"]
    rate = (pipe_loss + tank_loss) / collected
    if rate > 0.3:
        ctx.warn(
            "large_loss_rate",
            "The losses come to more than 30 % of what the collectors gather, which is far above the 10 % to "
            "20 % the annex expects.",
        )
    if difference <= 0.0:
        ctx.warn("no_loss", "The water is no warmer than the air around it, so nothing is lost.")
    return {
        "loss_rate": rate,
        "pipe_flux": pipe_flux,
        "tank_flux": tank_flux,
        "pipe_loss": pipe_loss,
        "tank_loss": tank_loss,
        "total_loss": pipe_loss + tank_loss,
        "collected": collected,
        "pipe_resistance": pipe_resistance,
        "tank_resistance": tank_resistance,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Heat loss rate of the pipes and the tank of a solar heating system (GB 50495, superseded edition)",
        version="1.0.0",
        summary=(
            "Heat a solar heating system loses from the insulation of its pipes and of its tank after annex D of "
            "GB 50495: the loss per m² of the insulated surface of a pipe and of a tank from the temperature the "
            "water is at and the air around it, and the share of the heat the collectors gather that these losses "
            "come to, which is the loss rate that the sizing of the collectors uses."
        ),
        keywords=(
            "heat loss rate of a solar system",
            "pipe insulation loss",
            "storage tank loss",
            "solar collector field loss",
            "insulation thickness of a solar system",
            "太阳能系统热损失率",
            "管路热损失",
            "贮热水箱热损失",
            "集热系统效率",
            "保温层厚度",
        ),
        inputs=(
            Param(
                "pipe_outer",
                "Outer diameter of the insulation of the pipe.",
                unit="m",
                symbol="D_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "pipe_inner",
                "Inner diameter of the insulation of the pipe, which is the outer diameter of the pipe itself.",
                unit="m",
                symbol="D_i",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "tank_thickness",
                "Thickness of the insulation of the tank.",
                unit="m",
                symbol="δ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                default=0.06,
                default_reason="a usual tank",
            ),
            Param(
                "conductivity",
                "Conductivity of the insulation.",
                unit="W/(m*K)",
                symbol="λ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
                default=0.04,
                default_reason="rock wool or a foam at the temperature of hot water",
            ),
            Param(
                "surface_coefficient",
                "Surface coefficient of the outside of the insulation.",
                unit="W/(m**2*K)",
                symbol="a",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=50.0,
                default=8.7,
                default_reason="a surface in still air indoors",
            ),
            Param(
                "water_temperature",
                "Temperature of the water, which a metal pipe or tank is taken to be at on the outside.",
                unit="degC",
                symbol="t",
                hard_min=0.0,
                hard_max=150.0,
                default=60.0,
                default_reason="a usual store of hot water",
            ),
            Param(
                "air_temperature",
                "Temperature of the air around the insulation.",
                unit="degC",
                symbol="t_a",
                hard_min=-40.0,
                hard_max=50.0,
                default=10.0,
                default_reason="a plant room in the heating season",
            ),
            Param(
                "pipe_area",
                "Surface area of the insulation of the pipes.",
                unit="m**2",
                symbol="A_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tank_area",
                "Surface area of the insulation of the tank.",
                unit="m**2",
                symbol="A_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "collector_area",
                "Gross area of the collectors.",
                unit="m**2",
                symbol="A_C",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "irradiance",
                "Solar irradiance on the plane of the collectors.",
                unit="W/m**2",
                symbol="G",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1400.0,
                default=700.0,
                default_reason="a usual design irradiance",
            ),
            Param(
                "collector_efficiency",
                "Mean efficiency of the collectors on their gross area.",
                unit="1",
                symbol="η_cd",
                hard_min=0.05,
                hard_max=0.9,
                default=0.45,
                default_reason="a flat plate collector over a heating season",
            ),
        ),
        outputs=(
            Output(
                "loss_rate", "Share of the heat the collectors gather that the pipes and the tank lose.", "1", "η_L"
            ),
            Output(
                "pipe_flux", "Heat the insulation of a pipe loses for every m² of its outer surface.", "W/m**2", "q_l"
            ),
            Output("tank_flux", "Heat the insulation of the tank loses for every m² of its surface.", "W/m**2", "q"),
            Output("pipe_loss", "Heat the pipes lose.", "W", "Q_1"),
            Output("tank_loss", "Heat the tank loses.", "W", "Q_2"),
            Output("total_loss", "Heat the pipes and the tank lose together.", "W", "Q_L"),
            Output("collected", "Heat the collectors gather.", "W", "Q_c"),
            Output(
                "pipe_resistance",
                "Thermal resistance of the insulation of a pipe, referred to its outer surface.",
                "m**2*K/W",
                "R_1",
            ),
            Output("tank_resistance", "Thermal resistance of the insulation of the tank.", "m**2*K/W", "R_2"),
        ),
        formulas=(
            "q_l = (t − t_a)/[D_0/(2·λ)·ln(D_0/D_i) + 1/a_0]",
            "q = (t − t_a)/(δ/λ + 1/a)",
            "η_L = (q_l·A_1 + q·A_2)/(G·A_C·η_cd)",
            "δ of a round tank = (D_0 − D_i)/2",
        ),
        assumptions=(
            (
                "The water is hot enough that the outside of a metal pipe or tank is at the temperature of the water, "
                "which is what the annex says to take."
            ),
            "The insulation is dry, whole and the same thickness everywhere.",
            (
                "The collectors gather at the irradiance and the efficiency that are given, which is the point the "
                "loss rate is referred to."
            ),
        ),
        limitations=(
            (
                "The annex itself says that the rate may be taken as 10 % to 20 % for a system that stores over a "
                "short term and 10 % to 15 % for one that stores over a season, and that the formulas are for when it "
                "has to be worked out exactly."
            ),
            (
                "Valves, flanges, supports and every metre of pipe that was not insulated lose far more than the "
                "insulated surface. Add them, or the rate comes out too small."
            ),
            (
                "The loss of a pipe is per m² of the outer surface of the insulation, not per metre of pipe. Work the "
                "area out from the outer diameter."
            ),
            (
                "This calculation follows GB 50495-2009. The edition of 2019 replaces it, so the result is for "
                "reference only."
            ),
        ),
        sources=(GB_50495_LOSS,),
        related=(
            "mechanical/N-8405",
            "mechanical/N-8406",
            "mechanical/N-8411",
            "mechanical/N-8404",
        ),
        formula=_formula,
    )
)
