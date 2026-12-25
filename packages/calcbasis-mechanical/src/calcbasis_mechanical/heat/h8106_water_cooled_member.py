"""mechanical/H-8106 — water cooled parts in a furnace."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import own, positive, scope_error, temperature
from ._radiation import AHTT_ENCLOSURE, emissive_power, emissivity

CALC_ID = "mechanical/H-8106"


WATER = 4.15e6  # J/(m³·K), density times specific heat of water at 20 to 60 °C, from IAPWS-IF97
COOLED = own(
    "Cooled pipe in a furnace",
    "Derived from the balance of radiation and convection on the surface with conduction through the cover; the "
    "heat capacity of water comes from mechanical/P-123.",
)


def _formula(v, ctx):
    furnace, first, last = v["furnace_temperature"], v["water_in"], v["water_out"]
    if not 0.0 <= first < last <= 100.0:
        raise scope_error(CALC_ID, "the water has to warm up between 0 and 100 °C.", "Check water_in and water_out.")
    if furnace <= 100.0:
        raise scope_error(CALC_ID, "the furnace is not above 100 °C.", "Check furnace_temperature.")
    d, bore, s = v["pipe_diameter"] / 1000.0, v["bore"] / 1000.0, v["cover_thickness"] / 1000.0
    if bore >= d:
        raise scope_error(CALC_ID, "the bore is not smaller than the pipe.", "Check the diameters.")
    water = (first + last) / 2.0
    source, h = emissive_power(furnace), v["convection_coefficient"]

    def flux(t):
        return v["exchange_factor"] * (source - emissive_power(t)) + h * (furnace - t)

    bare = flux(water)
    out = {}
    mean = bare
    if s > 0.0:
        if v["cover_conductivity"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a cover needs cover_conductivity.",
                hint="Give it, or leave the cover out.",
            )
        wider = 1.0 + 2.0 * s / d
        resistance = d / 2.0 * math.log(wider) / v["cover_conductivity"]
        low, high = water, furnace
        for _ in range(100):
            middle = (low + high) / 2.0
            low, high = (middle, high) if (middle - water) / resistance < flux(middle) * wider else (low, middle)
        covered = (high - water) / resistance
        mean = (1.0 - v["covered_share"]) * bare + v["covered_share"] * covered
        out = {"cover_surface": high, "covered_flux": covered / 1000.0}
    area = math.pi * d * v["length"]
    heat = mean * area
    volume = heat / (WATER * (last - first))
    out |= {
        "heat_taken": heat / 1000.0,
        "bare_heat": bare * area / 1000.0,
        "saved_share": 1.0 - mean / bare,
        "water_flow": volume * 3600.0,
        "water_velocity": volume / (math.pi * bore * bore / 4.0),
        "bare_flux": bare / 1000.0,
    }
    if v["available_share"] is not None:
        out["fuel_power"] = heat / 1000.0 / v["available_share"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Water cooled pipes, skids and frames in a furnace: heat taken and water needed",
        version="1.0.0",
        summary=(
            "Heat that a water cooled skid pipe, door frame, lance or roll takes out of a furnace, bare or "
            "covered with refractory, the water it needs, its velocity, and the heat a cover saves."
        ),
        keywords=(
            "water cooled furnace parts heat loss",
            "skid pipe heat loss",
            "skid insulation saving",
            "furnace cooling water flow",
            "water cooled door frame",
            "炉内水冷件热损失",
            "水冷管带走热量",
            "炉底水管绝热包扎",
            "冷却水量计算",
            "水冷炉门框",
            "水梁热损失",
        ),
        inputs=(
            temperature("furnace_temperature", "Temperature of the furnace around the part.", "t_f"),
            positive("pipe_diameter", "Outer diameter of the pipe.", "mm", "D"),
            positive("bore", "Inner diameter of the pipe.", "mm", "D_i"),
            positive("length", "Length of pipe in the furnace.", "m", "L"),
            emissivity(
                "exchange_factor",
                "Factor of the radiation between furnace and surface, at most the emissivity of the surface.",
                "ε",
            ),
            Param(
                "convection_coefficient",
                "Coefficient of convection from the furnace gas.",
                unit="W/(m**2*K)",
                symbol="h_c",
                hard_min=0.0,
                default=0.0,
                default_reason="radiation alone",
            ),
            Param(
                "cover_thickness",
                "Thickness of a refractory cover.",
                unit="mm",
                symbol="s",
                hard_min=0.0,
                default=0.0,
                default_reason="bare pipe",
            ),
            positive(
                "cover_conductivity",
                "Conductivity of the cover at its mean temperature.",
                "W/(m*K)",
                "k",
                required=False,
            ),
            Param(
                "covered_share",
                "Share of the length that is covered.",
                unit="1",
                symbol="x_c",
                hard_min=0.0,
                hard_max=1.0,
                default=1.0,
                default_reason="covered throughout",
            ),
            temperature("water_in", "Temperature of the water at the inlet.", "t_1"),
            temperature("water_out", "Highest temperature of the water at the outlet.", "t_2"),
            Param(
                "available_share",
                "Share of the fuel heat that stays in the furnace, from mechanical/H-8104.",
                unit="1",
                symbol="η_a",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.5,
                required=False,
            ),
        ),
        outputs=(
            Output("heat_taken", "Heat to the water.", "kW", "Q"),
            Output("bare_heat", "Heat to the water without a cover.", "kW", "Q_0"),
            Output("saved_share", "Share saved by the cover.", "1", "x_s"),
            Output("water_flow", "Water needed.", "m**3/h", "V"),
            Output("water_velocity", "Velocity of the water in one pipe.", "m/s", "w"),
            Output("bare_flux", "Heat flux on the bare pipe.", "kW/m**2", "q_0"),
            Output("cover_surface", "Surface temperature of the cover.", "degC", "t_s"),
            Output("covered_flux", "Heat flux under the cover, per area of pipe.", "kW/m**2", "q_1"),
            Output("fuel_power", "Fuel power that this heat takes.", "kW", "P"),
        ),
        formulas=(
            "q(t) = ε·σ·(T_f⁴ − T⁴) + h_c·(t_f − t), t_w = (t_1 + t_2)/2",
            "q_0 = q(t_w), Q_0 = π·D·L·q_0",
            "q_1 = (t_s − t_w)/(D/(2·k)·ln(1 + 2·s/D)) = q(t_s)·(1 + 2·s/D)",
            "Q = π·D·L·((1 − x_c)·q_0 + x_c·q_1), x_s = 1 − Q/Q_0",
            "V = Q/(ρ·c·(t_2 − t_1)), ρ·c = 4.15 MJ/(m³·K), w = V/(π·D_i²/4), P = Q/η_a",
        ),
        assumptions=(
            (
                "The surface of the metal is as cold as the water: its true temperature is higher by some tens of "
                "kelvins, which hardly changes the radiation."
            ),
            "The furnace surrounds the part on all sides with one temperature.",
        ),
        limitations=(
            (
                "Hard water leaves scale on a hot wall, and scale lets the pipe burn: keep the outlet cool; the "
                "velocity has to stop steam bubbles from resting at the wall."
            ),
            (
                "Covers crack and fall off: count the bare share honestly, for a tenth of bare pipe can take as much "
                "heat as the rest."
            ),
        ),
        sources=(
            COOLED,
            AHTT_ENCLOSURE,
        ),
        related=(
            "mechanical/H-8103",
            "mechanical/H-8104",
            "mechanical/H-1002",
        ),
        formula=_formula,
    )
)
