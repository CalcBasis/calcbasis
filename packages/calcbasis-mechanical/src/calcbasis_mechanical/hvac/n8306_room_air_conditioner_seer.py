"""mechanical/N-8306 — seasonal energy efficiency of a fixed speed room air conditioner."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GB_21455_SEER

CALC_ID = "mechanical/N-8306"


def _formula(v, ctx):
    full35, power35 = v["rated_capacity"], v["rated_power"]
    full29, power29 = v["low_capacity"], v["low_power"]
    factor = v["degradation"]
    load_total, energy_total, hours_total = 0.0, 0.0, 0.0
    cycling_hours, short_hours = 0.0, 0.0
    for row in v["bins"]:
        temperature, hours = row["temperature"], row["hours"]
        if hours <= 0.0:
            continue
        hours_total += hours
        load = full35 * (temperature - 23.0) / (35.0 - 23.0)
        if load < 0.0:
            load = 0.0
        capacity = full35 + (full29 - full35) * (35.0 - temperature) / (35.0 - 29.0)
        power = power35 + (power29 - power35) * (35.0 - temperature) / (35.0 - 29.0)
        if capacity <= 0.0 or power <= 0.0:
            raise CalcError(
                "out_of_scope",
                "The straight line of equations A.4 and A.6 gives a capacity or a power at or below zero at "
                f"{temperature:g} °C, which the method cannot work with.",
                hint="Check the two test points: the capacity and the power at 29 °C should be close to the "
                "rated values, about 1.077 and 0.914 times them.",
            )
        if load >= capacity:
            load_total += capacity * hours
            energy_total += power * hours
            short_hours += hours
        else:
            share = load / capacity
            part_load = 1.0 - factor * (1.0 - share)
            load_total += load * hours
            energy_total += share * power * hours / part_load
            cycling_hours += hours
    if hours_total <= 0.0 or energy_total <= 0.0:
        raise CalcError(
            "out_of_scope",
            "The bins add up to no hours of running, so the season has nothing to average over.",
            hint="Give the hours of table B.1, or the hours of the place the machine runs in.",
        )
    if short_hours > 0.0:
        ctx.warn(
            "load_above_capacity",
            "At some temperatures the building load is above what the machine can give, so it runs without "
            "stopping and the room stays warmer than wanted.",
        )
    return {
        "seasonal_efficiency": load_total / energy_total,
        "seasonal_load": load_total / 1000.0,
        "seasonal_energy": energy_total / 1000.0,
        "season_hours": hours_total,
        "rated_efficiency": full35 / power35,
        "oversize_hours": cycling_hours,
        "shortfall_hours": short_hours,
    }


register(
    Calculation(
        id=CALC_ID,
        name=(
            "Seasonal energy efficiency ratio of a fixed speed room air conditioner over the cooling season (GB "
            "21455 annex A)"
        ),
        version="1.0.0",
        summary=(
            "Seasonal energy efficiency ratio of a room air conditioner with a fixed speed compressor, after "
            "annex A of GB 21455 of China: the building load rises along a straight line from nothing at 23 °C to "
            "the rated capacity at 35 °C, the capacity and the power of the machine are carried from the two test "
            "points at 35 °C and 29 °C to every temperature of the season, the machine cycles wherever the load "
            "is below its capacity and its power is raised by the part load factor for that, and the heat it "
            "takes away over the season divided by the electricity it uses is the figure."
        ),
        keywords=(
            "seasonal energy efficiency ratio of a room air conditioner",
            "cooling seasonal total load",
            "cooling seasonal total energy",
            "part load factor",
            "building load line",
            "房间空调器季节能效比",
            "制冷季节耗电量",
            "部分负荷系数",
            "建筑冷负荷线",
            "定频空调能效",
        ),
        inputs=(
            Param(
                "rated_capacity",
                "Cooling capacity measured at the rated cooling condition, 35 °C outdoors.",
                unit="W",
                symbol="φ_ful(35)",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5e5,
            ),
            Param(
                "rated_power",
                "Power measured at the rated cooling condition.",
                unit="W",
                symbol="P_ful(35)",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5e5,
            ),
            Param(
                "low_capacity",
                "Cooling capacity measured at the low temperature cooling condition, 29 °C outdoors. Table A.3 lets it be worked out as 1.077 times the rated capacity where that test is not run.",
                unit="W",
                symbol="φ_ful(29)",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5e5,
            ),
            Param(
                "low_power",
                "Power measured at the low temperature cooling condition. Table A.3 lets it be worked out as 0.914 times the rated power.",
                unit="W",
                symbol="P_ful(29)",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5e5,
            ),
            Param(
                "degradation",
                "Degradation factor of the cycling, which equation A.9 works out from the intermittent cooling test.",
                unit="1",
                symbol="C_D",
                hard_min=0.0,
                hard_max=0.5,
                default=0.25,
                default_reason="the value the standard uses where the intermittent test is not run",
            ),
            Param(
                "bins",
                "Temperatures of the cooling season and the hours at each of them. Table B.1 of the standard gives the national mean: 24 °C to 38 °C with 54, 96, 97, 113, 98, 96, 110, 107, 105, 94, 76, 61, 22, 5 and 2 hours, 1 136 hours in all.",
                kind="table",
                min_rows=1,
                max_rows=30,
                fields=(
                    Param(
                        "temperature",
                        "Outdoor temperature of that bin.",
                        unit="degC",
                        symbol="t_j",
                        hard_min=15.0,
                        hard_max=50.0,
                    ),
                    Param(
                        "hours",
                        "Hours of the season at that temperature.",
                        unit="h",
                        symbol="n_j",
                        hard_min=0.0,
                        hard_max=10000.0,
                    ),
                ),
            ),
        ),
        outputs=(
            Output("seasonal_efficiency", "Seasonal energy efficiency ratio of the machine.", "1", "SEER"),
            Output("seasonal_load", "Heat the machine takes away over the season.", "kW*h", "CSTL"),
            Output("seasonal_energy", "Electricity the machine uses over the season.", "kW*h", "CSTE"),
            Output("season_hours", "Hours of the season the bins add up to.", "h", "Σn"),
            Output("rated_efficiency", "Energy efficiency ratio at the rated condition, for comparison.", "1", "EER"),
            Output("oversize_hours", "Hours the machine cycles because the load is below its capacity.", "h", "n_c"),
            Output(
                "shortfall_hours",
                "Hours the load is above the capacity of the machine, which it then cannot hold.",
                "h",
                "n_s",
            ),
        ),
        formulas=(
            "L_c(t_j) = φ_ful(35)·(t_j − 23)/(35 − 23)",
            "φ_ful(t_j) = φ_ful(35) + [φ_ful(29) − φ_ful(35)]·(35 − t_j)/(35 − 29)",
            "P_ful(t_j) = P_ful(35) + [P_ful(29) − P_ful(35)]·(35 − t_j)/(35 − 29)",
            "X(t_j) = L_c(t_j)/φ_ful(t_j), PLF(t_j) = 1 − C_D·[1 − X(t_j)]",
            "CSTL = Σ L_c(t_j)·n_j below the balance point, Σ φ_ful(t_j)·n_j above it",
            "CSTE = Σ X(t_j)·P_ful(t_j)·n_j/PLF(t_j), SEER = CSTL/CSTE",
        ),
        assumptions=(
            "The compressor runs at one speed, which is the case annex A covers with equations A.1 to A.9.",
            (
                "The capacity and the power of the machine follow a straight line through the two test points, which "
                "is what equations A.4 and A.6 say."
            ),
            (
                "Where the load is above the capacity the machine runs without stopping and takes away what it can, "
                "which is the second sum of equation A.3."
            ),
            "The indoor conditions are those of table A.1, 27 °C dry bulb and 19 °C wet bulb.",
        ),
        limitations=(
            (
                "This follows the fixed speed procedure alone. The variable speed procedure of equations A.10 to "
                "A.27, which needs the capacity and the power at the intermediate and the smallest speed as well, is "
                "not worked out here."
            ),
            (
                "The hours of table B.1 are a national mean for China. A machine in one city sees other hours, and "
                "the figure then says less about what it will use there."
            ),
            (
                "The straight building load line of equation A.1 stands for a mean dwelling. It is not the load of a "
                "particular room, which mechanical/N-1001 and mechanical/N-2101 work out."
            ),
            (
                "The standard sets the grades the figure is judged against, which this does not read; it works the "
                "figure out only."
            ),
            (
                "The result follows the measured values handed in. A machine measured another way, or one with a "
                "capacity that moves with the humidity, is outside this."
            ),
        ),
        sources=(GB_21455_SEER,),
        related=(
            "mechanical/N-8303",
            "mechanical/N-8304",
            "mechanical/N-8302",
            "mechanical/N-8305",
        ),
        formula=_formula,
    )
)
