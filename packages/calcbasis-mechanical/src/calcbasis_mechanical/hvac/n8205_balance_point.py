"""mechanical/N-8205 — balance point of a heat pump."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import own, scope_error

CALC_ID = "mechanical/N-8205"


def _formula(v, ctx):
    cold, base, load = v["design_temperature"], v["no_load_temperature"], v["design_load"]
    if base <= cold:
        raise scope_error(
            CALC_ID, "the building needs no heat at the design temperature.", "Check no_load_temperature."
        )
    if v["high_point"] <= v["low_point"]:
        raise scope_error(CALC_ID, "the two points of the capacity are in the wrong order.", "low_point is the colder.")
    slope = load / (base - cold)
    gain = (v["high_capacity"] - v["low_capacity"]) / (v["high_point"] - v["low_point"])
    if gain < 0.0:
        raise scope_error(
            CALC_ID, "the capacity falls when it gets warmer.", "Check the two capacities. An air source unit gains."
        )
    at_design = v["low_capacity"] + gain * (cold - v["low_point"])
    if at_design <= 0.0:
        raise scope_error(
            CALC_ID, "the line gives no capacity at the design temperature.", "Give a point nearer to that temperature."
        )
    balance = (slope * base - v["low_capacity"] + gain * v["low_point"]) / (slope + gain)
    if balance < cold:
        ctx.warn("larger_than_load", "The heat pump covers the design load alone. The balance point is below it.")
    if not v["low_point"] - 1e-9 <= cold <= v["high_point"] + 1e-9:
        ctx.warn("extrapolated", "The design temperature is outside the two points of the capacity.")
    return {
        "balance_temperature": balance,
        "balance_load": slope * (base - balance),
        "design_capacity": at_design,
        "auxiliary_heat": max(0.0, load - at_design),
        "covered_share": min(1.0, at_design / load),
        "load_slope": slope,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Heat pump: balance point temperature and auxiliary heat",
        version="1.0.0",
        summary=(
            "Outdoor temperature at which the capacity of an air source heat pump equals the heat load of the "
            "building, and the auxiliary heat needed at the design temperature."
        ),
        keywords=(
            "balance point temperature",
            "auxiliary heat",
            "supplementary heating",
            "bivalent heat pump",
            "heat pump capacity line",
            "building load line",
            "平衡点温度",
            "辅助加热量",
            "辅助热源",
            "热泵平衡点",
            "双能源运行",
        ),
        inputs=(
            Param(
                "design_load",
                "Heat load of the building at the design temperature.",
                unit="kW",
                symbol="Q_d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "design_temperature",
                "Outdoor design temperature.",
                unit="degC",
                symbol="t_d",
                hard_min=-60.0,
                hard_max=20.0,
            ),
            Param(
                "no_load_temperature",
                "Outdoor temperature at which the building needs no heat.",
                unit="degC",
                symbol="t_0",
                hard_min=-10.0,
                hard_max=30.0,
                default=16.0,
                default_reason="room at 20 °C with some heat from persons and equipment",
            ),
            Param(
                "low_point",
                "Colder outdoor temperature for which the capacity is known.",
                unit="degC",
                symbol="t_a",
                hard_min=-60.0,
                hard_max=25.0,
            ),
            Param(
                "low_capacity",
                "Heating capacity at the colder temperature, with defrosting.",
                unit="kW",
                symbol="Q_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "high_point",
                "Warmer outdoor temperature for which the capacity is known.",
                unit="degC",
                symbol="t_b",
                hard_min=-50.0,
                hard_max=40.0,
            ),
            Param(
                "high_capacity",
                "Heating capacity at the warmer temperature, with defrosting.",
                unit="kW",
                symbol="Q_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("balance_temperature", "Balance point temperature.", "degC", "t_bp"),
            Output("balance_load", "Heat load at the balance point.", "kW", "Q_bp"),
            Output("design_capacity", "Capacity of the heat pump at the design temperature.", "kW", "Q_hp"),
            Output("auxiliary_heat", "Auxiliary heat at the design temperature.", "kW", "Q_x"),
            Output("covered_share", "Share of the design load that the heat pump covers.", "1", "s_h"),
            Output("load_slope", "Heat load per kelvin.", "kW/K", "K_b"),
        ),
        formulas=(
            "K_b = Q_d/(t_0 − t_d)",
            "k_c = (Q_b − Q_a)/(t_b − t_a)",
            "t_bp = (K_b·t_0 − Q_a + k_c·t_a)/(K_b + k_c)",
            "Q_bp = K_b·(t_0 − t_bp)",
            "Q_hp = Q_a + k_c·(t_d − t_a)",
            "Q_x = max(Q_d − Q_hp, 0)",
            "s_h = min(Q_hp/Q_d, 1)",
        ),
        assumptions=(
            "The heat load falls in a straight line to zero at t_0.",
            "The capacity follows a straight line through the two points.",
        ),
        limitations=(
            "Below the lowest outdoor temperature of the heat pump all heat must come from another source.",
            "Between 0 and 5 °C frost can press the capacity below the straight line.",
            (
                "The auxiliary heat over the winter needs the hours of each temperature; this calculation gives the "
                "peak only."
            ),
        ),
        sources=(
            own("Crossing of the load line and the capacity line", "Two straight lines over the outdoor temperature."),
        ),
        related=(
            "mechanical/N-8204",
            "mechanical/N-8002",
        ),
        formula=_formula,
    )
)
