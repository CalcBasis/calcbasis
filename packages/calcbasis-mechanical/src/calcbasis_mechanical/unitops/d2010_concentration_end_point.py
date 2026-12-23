"""mechanical/D-2010 — end point of a batch concentration from the density."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._common import BALANCE, positive, scope_error, share

CALC_ID = "mechanical/D-2010"


def _formula(v, ctx):
    x1, x2 = v["start_solids"], v["end_solids"]
    if not 0.0 < x1 < x2:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the batch must hold some solids at the start and a greater share at the end.",
            hint="Both are mass fractions of dissolved solids.",
        )
    solids, water = v["solids_density"], v["water_density"]

    def density(x: float) -> float:
        return 1.0 / (x / solids + (1.0 - x) / water)

    start = v["start_mass"]
    end = start * x1 / x2
    out = {
        "end_density": density(x2),
        "start_density": density(x1),
        "end_mass": end,
        "end_volume": end / density(x2),
        "start_volume": start / density(x1),
        "water_to_remove": start - end,
        "volume_ratio": end / density(x2) / (start / density(x1)),
    }
    if v["measured_density"] is not None:
        if abs(solids - water) < 1e-6 * water:
            raise scope_error(CALC_ID, "solids and water have the same density.", "Use the refractive index instead.")
        now = (1.0 / water - 1.0 / v["measured_density"]) / (1.0 / water - 1.0 / solids)
        if not 1e-9 < now <= 1.0:
            raise scope_error(
                CALC_ID,
                "the measured density lies outside the range from water to pure solids.",
                "Check the reading and its temperature.",
            )
        out["solids_now"] = now
        out["water_left"] = start * x1 * (1.0 / now - 1.0 / x2)
        if now > x2:
            ctx.warn("past_the_end", "The batch is already stronger than wanted: water_left is the water to add back.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="End point of a batch concentration from the density",
        version="1.0.0",
        summary=(
            "Density, mass and volume at which a batch in an evaporator has reached the wanted share of solids, "
            "and from a density reading the solids now and the water still to boil off."
        ),
        keywords=(
            "evaporation end point",
            "solids from density",
            "density of a solution",
            "batch concentration",
            "hydrometer reading",
            "浓缩终点",
            "密度判断浓度",
            "固含量换算",
            "波美度",
            "收膏",
        ),
        inputs=(
            positive("start_mass", "Mass of the batch at the start, with all feed added.", "kg", "m_1"),
            share("start_solids", "Mass fraction of dissolved solids at the start.", "x_1"),
            share("end_solids", "Mass fraction of dissolved solids wanted.", "x_2"),
            positive(
                "solids_density",
                "Density of the dissolved solids in solution, from one density measured at a known share of solids.",
                "kg/m**3",
                "ρ_s",
            ),
            positive(
                "water_density",
                "Density of water at the temperature of the reading.",
                "kg/m**3",
                "ρ_w",
                required=False,
                default=998.2,
                default_reason="water at 20 °C",
            ),
            positive(
                "measured_density", "Density read now, at the same temperature.", "kg/m**3", "ρ_m", required=False
            ),
        ),
        outputs=(
            Output("end_density", "Density at the end point.", "kg/m**3", "ρ_2"),
            Output("start_density", "Density at the start.", "kg/m**3", "ρ_1"),
            Output("end_mass", "Mass at the end point.", "kg", "m_2"),
            Output("end_volume", "Volume at the end point.", "m**3", "V_2"),
            Output("start_volume", "Volume at the start.", "m**3", "V_1"),
            Output("water_to_remove", "Water to boil off in all.", "kg", "W"),
            Output("volume_ratio", "Volume at the end over that at the start.", "1", "R_V"),
            Output("solids_now", "Mass fraction of solids at the reading.", "1", "x_m"),
            Output("water_left", "Water still to boil off at the reading.", "kg", "W_l"),
        ),
        formulas=(
            "ρ(x) = 1/[x/ρ_s + (1 − x)/ρ_w], ρ_1 = ρ(x_1), ρ_2 = ρ(x_2)",
            "m_2 = m_1·x_1/x_2, W = m_1 − m_2",
            "V_1 = m_1/ρ_1, V_2 = m_2/ρ_2, R_V = V_2/V_1",
            "x_m = (1/ρ_w − 1/ρ_m)/(1/ρ_w − 1/ρ_s)",
            "W_l = m_1·x_1·(1/x_m − 1/x_2)",
        ),
        assumptions=(
            ("The volumes of the solids in solution and of the water add up."),
            ("No solids are lost with droplets or as scale."),
        ),
        limitations=(
            (
                "Real solutions shrink a little on mixing. Fit the density of the solids near the end point, not "
                "at a weak solution."
            ),
            ("All densities belong to one temperature."),
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/D-2004",
            "mechanical/D-1101",
        ),
        formula=_formula,
    )
)
