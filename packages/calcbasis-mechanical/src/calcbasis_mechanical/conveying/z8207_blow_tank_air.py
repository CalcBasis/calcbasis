"""mechanical/Z-8207 — air demand and receiver of a blow tank system."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import TANK_AIR, gas_density

CALC_ID = "mechanical/Z-8207"


def _formula(v, ctx):
    outside, pressure = v["ambient_pressure"], v["conveying_pressure"]
    low, high = v["receiver_low"], v["receiver_high"]
    if not outside < pressure <= low < high:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the absolute pressures must rise from outside air over tank and receiver_low to receiver_high.",
            hint="Add the outside pressure to gauge readings.",
        )
    if v["demand_time"] > v["cycle_time"]:
        raise CalcError("invalid_value", f"{CALC_ID}: demand_time exceeds cycle_time.", hint="Check both times.")
    solid = 1000.0 * v["batch_mass"] / v["particle_density"]
    if solid >= v["tank_volume"]:
        raise CalcError("invalid_value", f"{CALC_ID}: the batch does not fit into the tank.", hint="Check units.")
    fill = (v["tank_volume"] - solid) * (pressure - outside) / outside
    carry = 1000.0 * v["batch_mass"] / v["loading"] / gas_density(outside, v["ambient_temperature"])
    replace = solid * pressure / outside
    total = fill + carry + replace
    return {
        "free_air_per_batch": total,
        "pressurising_air": fill,
        "conveying_air": carry,
        "replacing_air": replace,
        "compressor_flow": 60.0 * total / v["cycle_time"],
        "demand_flow": 60.0 * total / v["demand_time"],
        "receiver_volume": total * (1.0 - v["demand_time"] / v["cycle_time"]) * outside / (high - low),
        "air_per_tonne": total / v["batch_mass"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Air demand and receiver of a blow tank system",
        version="1.0.0",
        summary="Free air per batch of a blow tank system for pressurising, conveying and the air lost by venting, the mean flow of the compressor and the receiver volume that bridges the demand.",
        keywords=(
            "blow tank air consumption",
            "compressed air per batch",
            "air receiver",
            "dense phase air supply",
            "compressor size",
            "仓泵耗气量",
            "储气罐",
            "空压机供气量",
            "压缩空气",
            "用气量",
        ),
        inputs=(
            Param(
                "tank_volume",
                "Volume of the tank and of the pipe that is filled with pressure.",
                unit="m**3",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("batch_mass", "Mass of a batch.", unit="t", symbol="m_b", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "particle_density",
                "Density of the solid particles.",
                unit="kg/m**3",
                symbol="ρ_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "loading",
                "Mass of material over mass of conveying air.",
                symbol="μ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "conveying_pressure",
                "Absolute pressure in the tank while conveying.",
                unit="kPa",
                symbol="p_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cycle_time", "Time from batch to batch.", unit="s", symbol="t_c", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "demand_time",
                "Time per cycle in which air is drawn.",
                unit="s",
                symbol="t_d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "receiver_high",
                "Highest absolute pressure in the receiver.",
                unit="kPa",
                symbol="p_h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "receiver_low",
                "Lowest absolute pressure in the receiver.",
                unit="kPa",
                symbol="p_l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ambient_pressure",
                "Air pressure outside, absolute.",
                unit="kPa",
                symbol="p_a",
                required=False,
                default=101.325,
                default_reason="standard atmosphere at sea level",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ambient_temperature",
                "Temperature of the outside air.",
                unit="degC",
                symbol="T_a",
                required=False,
                default=20.0,
                default_reason="usual room temperature",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("free_air_per_batch", "Free air per batch.", "m**3", "V_b"),
            Output("pressurising_air", "Free air to fill the tank to its pressure.", "m**3", "V_p"),
            Output("conveying_air", "Free air that carries the material.", "m**3", "V_c"),
            Output(
                "replacing_air",
                "Free air that takes the place of the material and is lost with the vent.",
                "m**3",
                "V_r",
            ),
            Output("compressor_flow", "Mean free air flow of the compressor.", "m**3/min", "V_k"),
            Output("demand_flow", "Free air flow while air is drawn.", "m**3/min", "V_d"),
            Output("receiver_volume", "Least volume of the receiver.", "m**3", "V_s"),
            Output("air_per_tonne", "Free air per tonne of material.", "m**3/t", "V_t"),
        ),
        formulas=(
            "V_p = (V − m_b/ρ_p)·(p_c − p_a)/p_a, V_r = m_b/ρ_p·p_c/p_a",
            "V_c = m_b·R·T_a/(μ·p_a), V_b = V_p + V_c + V_r",
            "V_k = V_b/t_c, V_s = V_b·(1 − t_d/t_c)·p_a/(p_h − p_l)",
        ),
        assumptions=(
            "The air is an ideal gas and everything stays at the outside temperature.",
            "The compressor runs all the time at its mean flow; the receiver covers the rest of the demand.",
            "The tank is vented to the outside after every batch.",
        ),
        limitations=(
            "Leaks, purging of filters and moisture lost in the dryer are not counted.",
            "Pipes and valves between receiver and tank must pass the flow while air is drawn at the lowest receiver pressure.",
        ),
        sources=(TANK_AIR,),
        related=(
            "mechanical/Z-8206",
            "mechanical/F-9303",
            "mechanical/F-9001",
        ),
        formula=_formula,
    )
)
