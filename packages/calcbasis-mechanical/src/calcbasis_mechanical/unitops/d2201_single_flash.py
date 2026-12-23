"""mechanical/D-2201 — vapour from a hot solution in one flash stage."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import (
    BALANCE,
    BOILING_POINT_RISE,
    IF97,
    boiling_temperature,
    check_solution_temperature,
    heat_to_vapor,
    latent_heat,
    positive,
    scope_error,
    share,
)

CALC_ID = "mechanical/D-2201"


def _formula(v, ctx):
    vapor_temperature = boiling_temperature(CALC_ID, v["absolute_pressure"])
    solution = vapor_temperature + v["boiling_point_rise"] + v["approach"]
    check_solution_temperature(CALC_ID, solution)
    drop = v["feed_temperature"] - solution
    if drop <= 0.0:
        raise scope_error(
            CALC_ID,
            f"the feed is not hotter than the flash stage ({solution:.4g} °C): nothing evaporates.",
            "Heat the feed or lower the pressure.",
        )
    share_flashed = v["feed_heat"] / 1000.0 * drop / heat_to_vapor(solution, v["absolute_pressure"])
    if share_flashed >= 1.0:
        raise scope_error(CALC_ID, "all of the feed would evaporate.", "Check the specific heat and the temperatures.")
    vapor = v["feed_flow"] * share_flashed
    out = {
        "vapor_flow": vapor,
        "flashed_share": share_flashed,
        "liquid_flow": v["feed_flow"] - vapor,
        "liquid_temperature": solution,
        "vapor_temperature": vapor_temperature,
        "temperature_drop": drop,
        "concentration_ratio": 1.0 / (1.0 - share_flashed),
        "recoverable_heat": vapor * latent_heat(vapor_temperature) / 3600.0,
    }
    if v["feed_fraction"] is not None:
        out["liquid_fraction"] = v["feed_fraction"] / (1.0 - share_flashed)
        if out["liquid_fraction"] > 1.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the feed does not hold that much water. No result is returned.",
                hint="Check the mass fraction of the solute.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Single stage flash of a hot solution",
        version="1.0.0",
        summary=(
            "Vapour that forms when a hot solution enters a vessel at lower pressure, with the temperature and "
            "concentration of the liquid left. For flash evaporators, desalination stages and vacuum coolers."
        ),
        keywords=(
            "flash evaporation",
            "single stage flash",
            "flash vessel vapour",
            "MSF desalination stage",
            "vacuum flash cooling",
            "brine flash",
            "flash fraction",
            "闪蒸",
            "单级闪蒸",
            "闪蒸量",
            "海水淡化",
            "真空闪蒸冷却",
            "浓缩倍数",
        ),
        inputs=(
            positive("feed_flow", "Mass flow of the feed solution.", "kg/h", "F"),
            Param(
                "feed_temperature",
                "Temperature of the feed before the flash.",
                unit="degC",
                symbol="t_F",
                hard_min=0.0,
                hard_max=340.0,
            ),
            positive("absolute_pressure", "Absolute pressure in the flash vessel.", "kPa", "p"),
            positive(
                "feed_heat",
                "Specific heat of the feed.",
                "J/(kg*K)",
                "c_F",
                required=False,
                default=4186.0,
                default_reason="a dilute solution in water",
            ),
            BOILING_POINT_RISE,
            Param(
                "approach",
                "Temperature by which the liquid stays above equilibrium because the stage is short.",
                unit="delta_degC",
                symbol="Δt_n",
                required=False,
                default=0.0,
                default_reason="the liquid reaches equilibrium",
                hard_min=0.0,
                hard_max=50.0,
            ),
            share("feed_fraction", "Mass fraction of the solute in the feed.", "x_F", required=False),
        ),
        outputs=(
            Output("vapor_flow", "Vapour formed.", "kg/h", "V"),
            Output("flashed_share", "Share of the feed that evaporates.", "1", "f_v"),
            Output("liquid_flow", "Liquid left.", "kg/h", "L"),
            Output("liquid_temperature", "Temperature of the liquid left.", "degC", "t_1"),
            Output("vapor_temperature", "Condensing temperature of the vapour.", "degC", "t_v"),
            Output("temperature_drop", "Drop of the liquid temperature.", "delta_degC", "Δt"),
            Output("concentration_ratio", "Solute in the liquid left over that in the feed.", "1", "k_c"),
            Output("liquid_fraction", "Mass fraction of the solute in the liquid left.", "1", "x_L"),
            Output("recoverable_heat", "Heat the vapour gives when it condenses.", "kW", "q_v"),
        ),
        formulas=(
            "t_v = t_sat(p), t_1 = t_v + Δt_b + Δt_n, Δt = t_F − t_1",
            "f_v = c_F·Δt/{1000·[h_v(t_1, p) − h_w(t_1)]} (kJ/kg)",
            "V = F·f_v, L = F − V",
            "k_c = 1/(1 − f_v), x_L = k_c·x_F",
            "q_v = V·r(t_v)/3600",
        ),
        assumptions=(
            ("No heat from or to the surroundings. The solution mixes without heat effect."),
            ("The feed stays liquid until it enters the vessel."),
        ),
        limitations=(
            (
                "The distance to equilibrium depends on the length, the level and the load of the stage; take it "
                "from tests or a correlation."
            ),
            ("Gas dissolved in the feed also comes out and must be vented."),
        ),
        sources=(
            BALANCE,
            IF97,
        ),
        related=(
            "mechanical/D-2001",
            "mechanical/P-415",
            "mechanical/D-1204",
        ),
        formula=_formula,
    )
)
