"""mechanical/N-8208 — source water of heat pumps."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import own, scope_error

CALC_ID = "mechanical/N-8208"


def _formula(v, ctx):
    heating, load, change = v["mode"] == "heating", v["capacity"], v["water_change"]
    power = load / v["cop"]
    heat = load - power if heating else load + power
    flow = heat / (1.163 * change)
    out = {"water_flow": flow, "source_heat": heat, "power": power}
    if v["intake_temperature"] is not None:
        leaving = v["intake_temperature"] + (-change if heating else change)
        if leaving <= 0.0:
            raise scope_error(CALC_ID, "the water would freeze.", "Take a smaller water_change, with more water.")
        out["outlet_temperature"] = leaving
        if leaving < v["lowest_outlet"]:
            ctx.warn("near_freezing", "The water leaves colder than lowest_outlet. The evaporator may freeze.")
    if v["available_flow"] is not None:
        out["utilization"] = flow / v["available_flow"]
        out["largest_capacity"] = load * v["available_flow"] / flow
        if flow > v["available_flow"] * (1.0 + 1e-9):
            ctx.warn("not_enough_water", "The available water does not suffice for this capacity.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Water source heat pump: flow of source water",
        version="1.0.0",
        summary=(
            "Flow of ground, river, lake or loop water that a water source heat pump needs for heating or "
            "cooling, from its capacity, its coefficient of performance and the temperature change of the water."
        ),
        keywords=(
            "ground water heat pump",
            "source water flow",
            "water source heat pump",
            "water loop heat pump",
            "heat extracted from water",
            "surface water heat pump",
            "水源热泵",
            "地下水量",
            "水源侧流量",
            "地表水源热泵",
            "取热量",
        ),
        inputs=(
            Param(
                "mode",
                "heating: the machine takes heat from the water. cooling: it gives heat to the water.",
                kind="choice",
                choices=("heating", "cooling"),
                default="heating",
                default_reason="the case that cools the water",
            ),
            Param(
                "capacity",
                "Heating or cooling capacity to the building.",
                unit="kW",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cop",
                "Coefficient of performance in this mode.",
                symbol="COP",
                hard_min=1.0,
                hard_min_exclusive=True,
                hard_max=30.0,
            ),
            Param(
                "water_change",
                "Temperature change of the water.",
                unit="delta_degC",
                symbol="Δt",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=40.0,
            ),
            Param(
                "intake_temperature",
                "Temperature of the water at the intake.",
                unit="degC",
                symbol="t_1",
                hard_min=0.0,
                hard_max=45.0,
                required=False,
            ),
            Param(
                "lowest_outlet",
                "Lowest temperature at which the water may leave.",
                unit="degC",
                symbol="t_m",
                hard_min=0.0,
                hard_max=30.0,
                default=3.0,
                default_reason="some distance to freezing; ask the maker",
            ),
            Param(
                "available_flow",
                "Water that is available.",
                unit="m**3/h",
                symbol="G_a",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("water_flow", "Water flow.", "m**3/h", "G"),
            Output("source_heat", "Heat taken from or given to the water.", "kW", "Q_w"),
            Output("power", "Power of the machine.", "kW", "P"),
            Output("outlet_temperature", "Temperature of the water at the outlet.", "degC", "t_2"),
            Output("utilization", "Share of the available water.", "1", "u"),
            Output("largest_capacity", "Capacity that the available water allows.", "kW", "Q_max"),
        ),
        formulas=(
            "P = Q/COP",
            "Q_w = Q − P (heating), Q + P (cooling)",
            "G = Q_w/(1.163·Δt)",
            "t_2 = t_1 − Δt (heating), t_1 + Δt (cooling)",
            "u = G/G_a",
            "Q_max = Q/u",
        ),
        assumptions=(
            "Water has 1000 kg/m³ and 4.1868 kJ/(kg·K), so 1 m³/h changes by 1 K with 1.163 kW.",
            "All power of the machine goes into the heat.",
        ),
        limitations=(
            (
                "The well, the river or the lake must be able to give and take this water. Permits for ground water "
                "may limit the flow and the temperature change."
            ),
            "Pumps of the water are not in the power.",
            "Water with antifreeze has another specific heat.",
        ),
        sources=(
            own(
                "Heat balance of the machine",
                "Heat to the building is the heat from the water plus the power, and the other way round for cooling.",
            ),
        ),
        related=(
            "mechanical/N-7101",
            "mechanical/N-8101",
            "mechanical/N-8002",
        ),
        formula=_formula,
    )
)
