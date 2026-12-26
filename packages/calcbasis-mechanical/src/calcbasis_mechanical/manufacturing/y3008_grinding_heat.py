"""mechanical/Y-3008 — temperature of the ground surface."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GRIND_HEAT, scope_error

CALC_ID = "mechanical/Y-3008"


def _formula(v, ctx):
    speed = v["work_speed"] * 1000.0 / 60.0  # mm/s
    length = math.sqrt(v["depth_of_cut"] * v["wheel_diameter"])
    rate = v["depth_of_cut"] * speed
    flux = v["specific_energy"] * rate / length  # W/mm²
    # √(k·ρ·c) in W·√s/(m²·K); the contact lasts l_c/v_w
    effusivity = math.sqrt(v["conductivity"] * v["density"] * v["specific_heat"])
    per_energy = 1.064 * v["heat_share"] * 1.0e6 * rate / length * math.sqrt(length / speed) / effusivity
    rise = per_energy * v["specific_energy"]
    out = {
        "surface_temperature": v["start_temperature"] + rise,
        "temperature_rise": rise,
        "heat_flux": flux,
        "removal_rate": rate,
        "contact_length": length,
    }
    diffusivity = v["conductivity"] / (v["density"] * v["specific_heat"]) * 1.0e6  # mm²/s
    if speed * length / (4.0 * diffusivity) < 5.0:
        ctx.warn("slow_work", "The work moves slowly, so heat runs ahead of the wheel: the real temperature is lower.")
    if v["burn_temperature"] is not None:
        room = v["burn_temperature"] - v["start_temperature"]
        if room <= 0.0:
            raise scope_error(CALC_ID, "the burn temperature is not above the start temperature.", "Check both.")
        out["burn_energy"] = room / per_energy
        if rise > room:
            ctx.warn(
                "burn",
                "The surface gets hotter than the burn temperature: cut less, feed faster, dress or cool better.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Temperature of the ground surface",
        version="1.0.0",
        summary="Highest temperature of the work surface in grinding from the specific energy, depth of cut, work speed and the share of heat into the work, with the specific energy at which a burn temperature is reached.",
        keywords=(
            "grinding temperature",
            "grinding burn",
            "moving heat source",
            "specific grinding energy",
            "磨削温度",
            "磨削烧伤",
            "移动热源",
            "磨削比能",
        ),
        inputs=(
            Param(
                "specific_energy",
                "Specific grinding energy: power over volume removed per second.",
                unit="J/mm**3",
                symbol="e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "depth_of_cut",
                "Depth of cut of the wheel.",
                unit="mm",
                symbol="a_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "work_speed", "Speed of the work.", unit="m/min", symbol="v_w", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "wheel_diameter",
                "Diameter of the wheel, or the equivalent diameter.",
                unit="mm",
                symbol="d_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "heat_share",
                "Share of the heat that goes into the work.",
                symbol="ε",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "conductivity",
                "Thermal conductivity of the work.",
                unit="W/(m*K)",
                symbol="k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("density", "Density of the work.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "specific_heat",
                "Specific heat of the work.",
                unit="J/(kg*K)",
                symbol="c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "start_temperature",
                "Temperature of the work before the wheel.",
                unit="degC",
                symbol="T_0",
                required=False,
                default=20.0,
                default_reason="room temperature",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "burn_temperature",
                "Temperature at which the surface is harmed.",
                unit="degC",
                symbol="T_b",
                required=False,
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("surface_temperature", "Highest temperature of the surface.", "degC", "T_m"),
            Output("temperature_rise", "Rise of the temperature.", "delta_degC", "ΔT"),
            Output("heat_flux", "Heat flow into wheel, work and chips per area of contact.", "W/mm**2", "q"),
            Output("removal_rate", "Volume removed per second and millimetre of width.", "mm**2/s", "Q_w"),
            Output("contact_length", "Length of the contact.", "mm", "l_c"),
            Output("burn_energy", "Specific energy that just reaches the burn temperature.", "J/mm**3", "e_b"),
        ),
        formulas=(
            "l_c = √(a_e·d_e), Q_w = a_e·v_w",
            "q = e·Q_w/l_c",
            "ΔT = 1.064·ε·e·Q_w/√(k·ρ·c·l_c·v_w)",
        ),
        assumptions=(
            "Heat enters a thick body in a triangle over the contact and moves fast enough to flow only inwards.",
            "Constant material data.",
        ),
        limitations=(
            "The share of heat into the work decides the result and has to come from tests or a partition model: it is small for sharp cubic boron nitride and creep feed with coolant and large for dry grinding with aluminium oxide.",
            "Coolant that boils off in the contact raises the share suddenly.",
        ),
        sources=(GRIND_HEAT,),
        related=(
            "mechanical/Y-3007",
            "mechanical/Y-3005",
            "mechanical/Y-1302",
        ),
        formula=_formula,
    )
)
