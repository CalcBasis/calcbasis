"""mechanical/N-8103 — water cooled condenser: water flow and area."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_CONDENSER_COIL, missing
from .n8102_air_cooled_condenser import _condenser_heat, _log_mean

CALC_ID = "mechanical/N-8103"


def _formula(v, ctx):
    heat, ratio = _condenser_heat(v, ctx)
    inlet, rise = v["water_inlet"], v["water_rise"]
    outlet = inlet + rise
    mean = _log_mean(CALC_ID, v["condensing_temperature"], inlet, outlet)
    mass = heat / (4.187 * rise)
    out = {
        "heat_rejected": heat,
        "water_flow": 3.6 * mass,
        "water_mass": mass,
        "water_outlet": outlet,
        "mean_difference": mean,
        "area": 1000.0 * heat / (v["overall_coefficient"] * mean),
        "rejection_ratio": ratio,
        "approach": v["condensing_temperature"] - outlet,
    }
    speed, bore = v["tube_velocity"], v["inner_diameter"]
    if (speed is None) != (bore is None):
        raise missing(CALC_ID, "the tubes are half described.", "Give tube_velocity and inner_diameter together.")
    if speed is not None:
        out["tubes"] = 4.0 * mass / (1000.0 * math.pi * (bore / 1000.0) ** 2 * speed)
    if out["approach"] < 3.0:
        ctx.warn("small_approach", "Less than 3 K between the condensing temperature and the water needs much surface.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Water cooled condenser: heat rejected, cooling water and surface",
        version="1.0.0",
        summary=(
            "Heat that a water cooled condenser gives off, the cooling water that carries it away, the "
            "logarithmic mean temperature difference and the surface that the condenser needs, with the number of "
            "tubes at a chosen water velocity."
        ),
        keywords=(
            "water cooled condenser",
            "condenser cooling water",
            "shell and tube condenser",
            "condenser surface",
            "approach of a condenser",
            "tube velocity",
            "水冷冷凝器",
            "冷却水量",
            "壳管式冷凝器",
            "冷凝器传热面积",
            "冷凝温差",
            "管内流速",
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
                "water_inlet",
                "Temperature of the cooling water that enters.",
                unit="degC",
                symbol="t_wi",
                hard_min=0.0,
                hard_max=45.0,
            ),
            Param(
                "water_rise",
                "Rise of the water temperature over the condenser.",
                unit="delta_degC",
                symbol="Δt_w",
                hard_min=1.0,
                hard_max=20.0,
                default=5.0,
                default_reason="usual rise with a cooling tower",
            ),
            Param(
                "overall_coefficient",
                "Overall heat transfer coefficient on the surface to which the area belongs, with fouling.",
                unit="W/(m**2*K)",
                symbol="U_o",
                hard_min=1.0,
                hard_max=20000.0,
            ),
            Param(
                "tube_velocity",
                "Water velocity in the tubes, for their number.",
                unit="m/s",
                symbol="v_w",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
                required=False,
            ),
            Param(
                "inner_diameter",
                "Inner diameter of one tube, for their number.",
                unit="mm",
                symbol="d_i",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("heat_rejected", "Heat that the condenser gives off.", "kW", "Q_c"),
            Output("water_flow", "Cooling water.", "m**3/h", "V_w"),
            Output("water_outlet", "Temperature of the water that leaves.", "degC", "t_wo"),
            Output("mean_difference", "Logarithmic mean temperature difference.", "delta_degC", "Δt_m"),
            Output("area", "Surface of the condenser.", "m**2", "A_o"),
            Output("rejection_ratio", "Heat rejected over the refrigeration capacity.", "1", "HRR"),
            Output(
                "approach",
                "Difference between the condensing temperature and the water that leaves.",
                "delta_degC",
                "Δt_2",
            ),
            Output("tubes", "Tubes in one pass at the chosen velocity.", "1", "n_t"),
            Output("water_mass", "Cooling water by mass.", "kg/s", "m_w"),
        ),
        formulas=(
            "Q_c = Q_e + W, or HRR·Q_e",
            "m_w = Q_c/(c_pw·Δt_w), V_w = 3.6·m_w with 1000 kg/m³",
            "t_wo = t_wi + Δt_w",
            "Δt_m = (t_wo − t_wi)/ln[(t_c − t_wi)/(t_c − t_wo)]",
            "A_o = Q_c/(U_o·Δt_m)",
            "n_t = 4·m_w/(1000·π·d_i²·v_w)",
            "Δt_2 = t_c − t_wo",
        ),
        assumptions=(
            "The refrigerant condenses at one temperature over the whole surface.",
            "Water with 4.187 kJ/(kg·K) and 1000 kg/m³.",
            "The tubes of one pass share the water equally.",
        ),
        limitations=(
            "The coefficient must belong to the same surface as the area, usually the outside of the tubes.",
            (
                "Fouling on the water side decides the coefficient over the years. Clause 22.4 of the source puts it "
                "in the overall coefficient; it must be in U_o here too."
            ),
            ("A small approach saves compressor power and costs surface. Below about 3 K the surface rises quickly."),
            (
                "The water velocity should stay in the range that the maker allows, usually about 1 to 2.5 m/s, high "
                "enough to keep the tubes clean and low enough against erosion."
            ),
            "For the tower that cools the water use the cooling tower calculations, such as mechanical/N-9001.",
        ),
        sources=(NPTEL_CONDENSER_COIL,),
        related=(
            "mechanical/N-8102",
            "mechanical/N-9001",
            "mechanical/N-8001",
        ),
        formula=_formula,
    )
)
