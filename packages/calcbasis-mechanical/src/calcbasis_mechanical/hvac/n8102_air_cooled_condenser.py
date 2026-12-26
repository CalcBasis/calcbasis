"""mechanical/N-8102 — air cooled condenser: air flow and area."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_CONDENSER_COIL, missing, scope_error

CALC_ID = "mechanical/N-8102"


def _condenser_heat(v, ctx) -> tuple[float, float]:
    load, power, ratio = v["cooling_load"], v["compressor_power"], v["rejection_ratio"]
    if power is not None:
        if ratio is not None:
            raise scope_error(CALC_ID, "the power and the ratio are both given.", "Give only one of them.")
        return load + power, (load + power) / load
    if ratio is None:
        raise missing(CALC_ID, "the heat rejected is not known.", "Give compressor_power or rejection_ratio.")
    return ratio * load, ratio


def _log_mean(calc_id: str, hot: float, cold_in: float, cold_out: float) -> float:
    if hot <= cold_out:
        raise scope_error(
            calc_id, "the coolant reaches the condensing temperature.", "Raise the flow or lower its inlet temperature."
        )
    return (cold_out - cold_in) / math.log((hot - cold_in) / (hot - cold_out))


def _formula(v, ctx):
    heat, ratio = _condenser_heat(v, ctx)
    inlet, rise = v["air_temperature"], v["air_rise"]
    outlet = inlet + rise
    mean = _log_mean(CALC_ID, v["condensing_temperature"], inlet, outlet)
    mass = heat / (1.006 * rise)
    flow = 3600.0 * mass / v["air_density"]
    out = {
        "heat_rejected": heat,
        "air_flow": flow,
        "air_outlet": outlet,
        "mean_difference": mean,
        "area": 1000.0 * heat / (v["overall_coefficient"] * mean),
        "rejection_ratio": ratio,
        "approach": v["condensing_temperature"] - inlet,
    }
    if v["face_velocity"] is not None:
        out["face_area"] = flow / (3600.0 * v["face_velocity"])
    if out["approach"] < 5.0:
        ctx.warn("small_approach", "Less than 5 K between the condensing temperature and the air needs a large coil.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Air cooled condenser: heat rejected, air flow and surface",
        version="1.0.0",
        summary=(
            "Heat that an air cooled condenser has to give off, the air that carries it away, the mean "
            "temperature difference and the outside surface that the condenser needs, with its face area at a "
            "chosen face velocity."
        ),
        keywords=(
            "air cooled condenser",
            "condenser area",
            "heat rejection ratio",
            "condenser air flow",
            "LMTD condenser",
            "condenser face velocity",
            "风冷冷凝器",
            "冷凝器面积",
            "排热比",
            "冷凝器风量",
            "对数平均温差",
        ),
        inputs=(
            Param(
                "cooling_load",
                "Refrigeration capacity of the machine.",
                unit="kW",
                symbol="Q_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "compressor_power",
                "Power that the compressor takes up, for the heat that it adds.",
                unit="kW",
                symbol="W",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "rejection_ratio",
                "Heat rejected over the refrigeration capacity, if the power is not given.",
                symbol="HRR",
                hard_min=1.0,
                hard_max=2.5,
                required=False,
            ),
            Param(
                "condensing_temperature",
                "Condensing temperature.",
                unit="degC",
                symbol="t_c",
                hard_min=-20.0,
                hard_max=90.0,
            ),
            Param(
                "air_temperature",
                "Temperature of the air that enters.",
                unit="degC",
                symbol="t_i",
                hard_min=-30.0,
                hard_max=55.0,
            ),
            Param(
                "air_rise",
                "Rise of the air temperature over the condenser.",
                unit="delta_degC",
                symbol="Δt_a",
                hard_min=1.0,
                hard_max=25.0,
                default=8.0,
                default_reason="usual rise of an air cooled condenser",
            ),
            Param(
                "overall_coefficient",
                "Overall heat transfer coefficient on the outside surface, with fouling.",
                unit="W/(m**2*K)",
                symbol="U_o",
                hard_min=1.0,
                hard_max=20000.0,
            ),
            Param(
                "face_velocity",
                "Face velocity of the air, for the face area.",
                unit="m/s",
                symbol="V_f",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10.0,
                required=False,
            ),
            Param(
                "air_density",
                "Density of the air.",
                unit="kg/m**3",
                symbol="ρ_a",
                hard_min=0.5,
                hard_max=2.0,
                default=1.2,
                default_reason="air at about 20 °C at sea level",
            ),
        ),
        outputs=(
            Output("heat_rejected", "Heat that the condenser gives off.", "kW", "Q_c"),
            Output("air_flow", "Air through the condenser.", "m**3/h", "V_a"),
            Output("air_outlet", "Temperature of the air that leaves.", "degC", "t_o"),
            Output("mean_difference", "Logarithmic mean temperature difference.", "delta_degC", "Δt_m"),
            Output("area", "Outside surface of the condenser.", "m**2", "A_o"),
            Output("face_area", "Face area at the chosen face velocity.", "m**2", "A_fr"),
            Output("rejection_ratio", "Heat rejected over the refrigeration capacity.", "1", "HRR"),
            Output(
                "approach",
                "Difference between the condensing temperature and the air that enters.",
                "delta_degC",
                "Δt_1",
            ),
        ),
        formulas=(
            "Q_c = Q_e + W, or HRR·Q_e with HRR = 1 + 1/COP",
            "m_a = Q_c/(c_pa·Δt_a), V_a = 3600·m_a/ρ_a",
            "t_o = t_i + Δt_a",
            "Δt_m = (t_o − t_i)/ln[(t_c − t_i)/(t_c − t_o)]",
            "A_o = Q_c/(U_o·Δt_m)",
            "A_fr = V_a/(3600·V_f)",
        ),
        assumptions=(
            (
                "The refrigerant condenses at one temperature over the whole surface. The superheat at the inlet and "
                "the subcooling at the outlet are taken as part of it."
            ),
            "The air takes up all the heat and nothing is lost to the surroundings.",
            "Dry air with a specific heat of 1.006 kJ/(kg·K).",
        ),
        limitations=(
            (
                "Counting the superheated part as condensation puts the mean difference a little too low, so the "
                "surface comes out on the safe side."
            ),
            (
                "The overall coefficient has to be found on the same surface as the area, usually the outside with "
                "the fins. Use mechanical/N-5103 for the air side."
            ),
            "A condenser gets dirty. The coefficient must already hold the fouling that is expected.",
            "The air that leaves must not be drawn in again; the result says nothing about that.",
            "At high altitude the density falls and the air flow has to rise: give air_density for the place.",
        ),
        sources=(NPTEL_CONDENSER_COIL,),
        related=(
            "mechanical/N-5103",
            "mechanical/N-8103",
            "mechanical/N-8001",
        ),
        formula=_formula,
    )
)
