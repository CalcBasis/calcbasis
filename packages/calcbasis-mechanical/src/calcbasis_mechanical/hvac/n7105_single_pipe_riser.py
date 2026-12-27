"""mechanical/N-7105 — radiators one after another on a riser."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import own

CALC_ID = "mechanical/N-7105"


def _formula(v, ctx):
    rows = v["radiators"]
    total = sum(row["load"] for row in rows)
    supply, back = v["supply_temperature"], v["return_temperature"]
    if supply <= back:
        raise CalcError(
            "out_of_scope",
            "The water does not cool down in the riser.",
            hint="Give a return temperature below the supply temperature.",
        )
    capacity = total / (supply - back)
    flow = capacity / 1163.0  # 1 m³/h of water carries 1163 W per kelvin
    rated, exponent = v["rated_difference"], v["exponent"]
    temperature = supply
    factors, differences, entering = [], [], supply
    for row in rows:
        after = temperature - row["load"] / capacity
        difference = 0.5 * (temperature + after) - row["room_temperature"]
        if difference <= 0.0:
            raise CalcError(
                "out_of_scope",
                "The water reaching a radiator is no warmer than its room, so that radiator gives nothing off.",
                hint="Raise the supply temperature, lower the loads on the riser, or put fewer radiators on it.",
            )
        differences.append(difference)
        factors.append((rated / difference) ** (1.0 + exponent))
        entering = temperature
        temperature = after
    if min(differences) < 10.0:
        ctx.warn(
            "small_difference",
            "A radiator works at under 10 K, where a small change of the water temperature moves its output a long way.",
        )
    return {
        "water_flow": flow,
        "total_load": total,
        "radiator_count": float(len(rows)),
        "first_difference": differences[0],
        "last_difference": differences[-1],
        "last_entering_temperature": entering,
        "largest_factor": max(factors),
        "mean_factor": sum(f * row["load"] for f, row in zip(factors, rows, strict=True)) / total,
        "area_increase": sum(f * row["load"] for f, row in zip(factors, rows, strict=True)) / total - 1.0,
        "temperature_drop": supply - temperature,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Radiators one after another on a single pipe riser: water temperatures and the area each one needs",
        version="1.0.1",
        summary=(
            "Water temperatures down a single pipe riser where the radiators sit one after another: the flow of "
            "the riser from its load, the temperature in front of and behind each radiator, the difference each "
            "one works at, and how much larger its area has to be than that of a radiator at the rated "
            "difference."
        ),
        keywords=(
            "single pipe riser",
            "radiators in series",
            "water temperature down a riser",
            "area correction of a radiator",
            "radiator exponent",
            "单管顺流",
            "立管水温",
            "散热器串联",
            "面积修正",
            "散热器指数",
        ),
        inputs=(
            Param(
                "radiators",
                "Radiators on the riser, in the order the water passes them.",
                kind="table",
                min_rows=1,
                max_rows=30,
                fields=(
                    Param(
                        "load",
                        "Heat this radiator gives off.",
                        unit="W",
                        symbol="Q_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "room_temperature",
                        "Temperature of the room this radiator stands in.",
                        unit="degC",
                        symbol="t_n",
                        hard_min=0.0,
                        hard_max=40.0,
                        default=18.0,
                        default_reason="a heated room of a dwelling",
                    ),
                ),
            ),
            Param(
                "supply_temperature",
                "Temperature of the water going into the riser.",
                unit="degC",
                symbol="t_g",
                hard_min=30.0,
                hard_max=130.0,
                default=85.0,
                default_reason="a usual hot water system of 85/60",
            ),
            Param(
                "return_temperature",
                "Temperature of the water leaving the riser.",
                unit="degC",
                symbol="t_h",
                hard_min=20.0,
                hard_max=120.0,
                default=60.0,
                default_reason="a usual hot water system of 85/60",
            ),
            Param(
                "rated_difference",
                "Difference between the mean water and the room that the output of the radiator is rated at. Chinese catalogues use 64.5 K, which is 95/70 with a room at 18 °C.",
                unit="K",
                symbol="Δt_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
                default=64.5,
                default_reason="the difference Chinese catalogues are rated at",
            ),
            Param(
                "exponent",
                "Exponent of the radiator: its output grows with the difference raised to 1 + b. Between 0.2 and 0.4 for most radiators.",
                unit="1",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.6,
                default=0.3,
                default_reason="a usual radiator",
            ),
        ),
        outputs=(
            Output("water_flow", "Water the riser carries.", "m**3/h", "G"),
            Output("total_load", "Load of the riser.", "W", "Q"),
            Output("radiator_count", "Radiators on the riser.", "1", "n"),
            Output("first_difference", "Difference the first radiator works at.", "K", "Δt_1"),
            Output("last_difference", "Difference the last radiator works at.", "K", "Δt_n"),
            Output(
                "last_entering_temperature", "Temperature of the water going into the last radiator.", "degC", "t_e"
            ),
            Output("largest_factor", "Largest area factor on the riser.", "1", "f_max"),
            Output(
                "mean_factor",
                "Area of the whole riser over the area the same radiators would need at the rated difference.",
                "1",
                "f",
            ),
            Output(
                "area_increase", "How much more area the riser needs than radiators at the rated difference.", "1", "Δf"
            ),
            Output("temperature_drop", "Temperature the water loses down the riser.", "K", "Δt_r"),
        ),
        formulas=(
            "G = Q/[1.163·(t_g − t_h)]",
            "t_(i+1) = t_i − Q_i/(1.163·G)",
            "Δt_i = (t_i + t_(i+1))/2 − t_n,i",
            "f_i = (Δt_0/Δt_i)^(1 + b)",
            "f = Σ(f_i·Q_i)/ΣQ_i",
        ),
        assumptions=(
            (
                "All of the water of the riser passes every radiator, which is what a single pipe riser in straight "
                "flow does."
            ),
            "Water has 1000 kg/m³ and 4.1868 kJ/(kg·K), which make 1.163 Wh/(kg·K).",
            (
                "The pipes between the radiators lose nothing; what they do give off is counted as part of the load "
                "of the rooms."
            ),
            ("The output of a radiator follows the difference between its mean water and the room raised to 1 + b."),
        ),
        limitations=(
            (
                "The order of the radiators matters: the one at the end works at the smallest difference and needs "
                "the most area. Putting the large loads first makes that worse."
            ),
            (
                "The riser is worked out at the design condition. At part load the drops down the riser change, and "
                "the last radiator loses more of its output than the first."
            ),
            (
                "A riser with bypasses around the radiators carries only part of the water through each of them, and "
                "the drops are then smaller than these."
            ),
            (
                "The exponent and the rated difference both come from the catalogue of the radiator; the factor is "
                "only as good as they are."
            ),
        ),
        sources=(
            own(
                "Heat balance down a riser and the characteristic of a radiator",
                "Each radiator takes its heat out of the same stream of water, and the output of a radiator follows the difference of the temperatures raised to 1 + b, which is how its catalogue is written. No further constant is used.",
            ),
        ),
        related=(
            "mechanical/N-7001",
            "mechanical/N-7002",
            "mechanical/N-7207",
            "mechanical/N-7004",
        ),
        formula=_formula,
    )
)
