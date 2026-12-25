"""mechanical/H-5113 — cooling of an insulated vessel out of service."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import own, positive, scope_error, temperature
from ._insulation import AMBIENT, CONDUCTIVITY, SURFACE, THICKNESS

CALC_ID = "mechanical/H-5113"


def _missing(text, hint):
    return CalcError("missing_input", f"{CALC_ID}: {text}", hint=hint)


COOLING = own(
    "Cooling of a mixed store through an insulated wall",
    "Derived from the balance of energy of contents and wall with one temperature.",
)


def _formula(v, ctx):
    start, air = v["start_temperature"], v["ambient_temperature"]
    if start == air:
        raise scope_error(CALC_ID, "contents and air have the same temperature.", "Check the temperatures.")
    if v["duration"] is None and v["limit_temperature"] is None:
        raise _missing("nothing to find.", "Give duration or limit_temperature.")
    wall = v["insulation_thickness"] / 1000.0 / v["conductivity"] + 1.0 / v["coefficient"]
    conductance = v["area"] / wall + v["bridge_conductance"]
    capacity = v["contents_mass"] * v["contents_heat"] + v["metal_mass"] * v["metal_heat"]
    constant = capacity / conductance / 3600.0
    out = {
        "time_constant": constant,
        "start_loss": conductance * (start - air) / 1000.0,
        "conductance": conductance,
    }
    if v["duration"] is not None:
        change = (start - air) * math.expm1(-v["duration"] / constant)
        out["final_temperature"] = start + change
        out["temperature_change"] = change
        out["heat_lost"] = -capacity * change / 3.6e6
    limit = v["limit_temperature"]
    if limit is not None:
        share = (limit - air) / (start - air)
        if not 0.0 < share <= 1.0:
            raise scope_error(
                CALC_ID, "the limit does not lie between start and air.", "It would never be reached: check it."
            )
        out["time_to_limit"] = -constant * math.log(share)
        out["holding_power"] = conductance * (limit - air) / 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cooling of an insulated vessel or tank standing still",
        version="1.0.0",
        summary=(
            "Temperature of the contents after a shutdown, a night or a weekend, the time until they reach a "
            "limit, and the heater that would hold them: tanks, reactors, hot water stores, road tankers, cold "
            "stores that warm up."
        ),
        keywords=(
            "tank cool down time",
            "vessel cooling overnight",
            "temperature drop overnight insulated tank",
            "hold time hot tank",
            "standby heat loss tank",
            "停工降温时间",
            "过夜温降",
            "储罐降温",
            "设备停运后冷却",
            "保温容器温降",
        ),
        inputs=(
            positive("contents_mass", "Mass of the contents.", "kg", "m"),
            positive("contents_heat", "Specific heat of the contents.", "J/(kg*K)", "c"),
            Param(
                "metal_mass",
                "Mass of the vessel.",
                unit="kg",
                symbol="m_v",
                hard_min=0.0,
                default=0.0,
                default_reason="vessel left out, which is on the safe side",
            ),
            positive(
                "metal_heat", "Specific heat of the vessel.", "J/(kg*K)", "c_v", default=460.0, default_reason="steel"
            ),
            positive("area", "Outer area of the vessel.", "m**2", "A"),
            THICKNESS,
            CONDUCTIVITY,
            SURFACE,
            Param(
                "bridge_conductance",
                "Heat flow through supports and bare parts per kelvin.",
                unit="W/K",
                symbol="G_b",
                hard_min=0.0,
                default=0.0,
                default_reason="none",
            ),
            temperature("start_temperature", "Temperature of the contents at the start.", "t_0"),
            AMBIENT,
            positive("duration", "Time after the start.", "h", "τ", required=False),
            temperature("limit_temperature", "Temperature at which the time is wanted.", "t_m", required=False),
        ),
        outputs=(
            Output("time_constant", "Time constant.", "h", "T"),
            Output("start_loss", "Heat flow at the start; negative when it warms up.", "kW", "Q_0"),
            Output("final_temperature", "Temperature after the time.", "degC", "t"),
            Output("temperature_change", "Change over the time.", "delta_degC", "Δt"),
            Output("heat_lost", "Heat given off over the time.", "kW*h", "E"),
            Output("time_to_limit", "Time until the limit is reached.", "h", "τ_m"),
            Output("holding_power", "Heater that holds the limit temperature.", "kW", "P"),
            Output("conductance", "Heat flow per kelvin.", "W/K", "G"),
        ),
        formulas=(
            "G = A/(s/k + 1/h) + G_b, C = m·c + m_v·c_v, T = C/G",
            "t = t_a + (t_0 − t_a)·exp(−τ/T), Δt = t − t_0",
            "Q_0 = G·(t_0 − t_a), E = C·(t_0 − t)",
            "τ_m = T·ln((t_0 − t_a)/(t_m − t_a)), P = G·(t_m − t_a)",
        ),
        assumptions=(
            "Contents and wall have one temperature at every moment; the insulation stores no heat.",
            "The insulation is thin beside the vessel, so the vessel area counts for it.",
        ),
        limitations=(
            (
                "Without mixing the wall and the bottom get colder than the mean, and thick contents near the wall "
                "insulate the rest."
            ),
            "Nothing may freeze, set or boil on the way: for freezing see mechanical/H-6106.",
            "For a pipe use mechanical/P-809.",
        ),
        sources=(COOLING,),
        related=(
            "mechanical/P-809",
            "mechanical/H-5101",
            "mechanical/H-6106",
            "mechanical/H-2001",
        ),
        formula=_formula,
    )
)
