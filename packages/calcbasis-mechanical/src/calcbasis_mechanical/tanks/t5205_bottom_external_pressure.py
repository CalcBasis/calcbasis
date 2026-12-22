"""mechanical/T-5205 — tank bottom under vacuum and flood."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import DIAMETER, GRAVITY, GRAVITY_INPUT, OTHER_EDITIONS, WATER, api650, optional_zero, plan_area, positive
from ._pressure import check_vacuum

CALC_ID = "mechanical/T-5205"


def _formula(v, ctx):
    vacuum = v["external_pressure"]
    check_vacuum(CALC_ID, vacuum)
    liquid = WATER * v["specific_gravity"] * GRAVITY / 1000.0  # kPa per m
    plate = v["density"] * GRAVITY * v["bottom_thickness"] * 1e-6
    flood = WATER * v["flood_gravity"] * GRAVITY / 1000.0 * v["flood_level"]
    down = plate + liquid * v["liquid_level"]
    area = plan_area(v["diameter"])
    result = {
        "holding_pressure": down,
        "plate_pressure": plate,
        "flood_pressure": flood,
        "vacuum_net": vacuum - down,
        "flood_net": flood - down,
        "level_for_vacuum": max(vacuum - plate, 0.0) / liquid,
        "level_for_flood": max(flood - plate, 0.0) / liquid,
        "utilization": 100.0 * max(vacuum, flood) / down,
    }
    if vacuum > down * (1.0 + 1e-9):
        ctx.warn(
            "vacuum_lifts_bottom",
            "The vacuum lifts the bottom plates. Keep more liquid in or check the plate as a membrane.",
        )
    if flood > down * (1.0 + 1e-9):
        ctx.warn(
            "flood_lifts_bottom",
            f"The flood presses the bottom up. Keep at least {result['level_for_flood']:.4g} m of liquid in the tank.",
        )
    if v["tank_weight"] is not None:
        floating = flood * area - v["tank_weight"] - liquid * v["liquid_level"] * area
        result["buoyancy_net"] = floating
        result["level_against_floating"] = max(flood - v["tank_weight"] / area, 0.0) / liquid
        if floating > 1e-9 * v["tank_weight"]:
            ctx.warn("tank_floats", "The whole tank floats in the flood unless anchors hold it.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Tank bottom under vacuum and flood",
        version="1.0.0",
        summary=(
            "Whether vacuum in a storage tank or flood water around it lifts the bottom plates, and the lowest liquid level that "
            "keeps the bottom down and the tank from floating."
        ),
        keywords=(
            "tank bottom vacuum",
            "tank flooding",
            "tank flotation flood",
            "minimum liquid level flood",
            "bottom plate uplift",
            "储罐罐底外压",
            "储罐水淹",
            "储罐抗浮",
            "洪水储罐最低液位",
        ),
        inputs=(
            DIAMETER,
            positive("bottom_thickness", "Thickness of the bottom plates.", "mm", "t_b"),
            optional_zero("liquid_level", "Liquid that stays in the tank.", "m", "H_in", "an empty tank"),
            GRAVITY_INPUT,
            optional_zero("external_pressure", "External pressure (vacuum in the tank).", "kPa", "P_e", "no vacuum"),
            optional_zero("flood_level", "Flood level above the tank bottom.", "m", "H_out", "no flood"),
            Param(
                "flood_gravity",
                "Specific gravity of the flood liquid.",
                symbol="G_out",
                default=1.0,
                default_reason="fresh water",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive(
                "tank_weight",
                "Weight of the whole empty tank, with bottom and roof, for the check against floating.",
                "kN",
                "W_T",
                required=False,
            ),
            Param(
                "density",
                "Density of the bottom plates.",
                unit="kg/m**3",
                symbol="ρ",
                default=7850.0,
                default_reason="usual value for carbon steel",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("utilization", "Larger upward pressure over the pressure that holds the bottom.", "percent", "η"),
            Output("holding_pressure", "Pressure of plates and liquid on the ground.", "kPa", "p_h"),
            Output("plate_pressure", "Weight of the bottom plates per area.", "kPa", "p_b"),
            Output("flood_pressure", "Pressure of the flood under the bottom.", "kPa", "p_f"),
            Output("vacuum_net", "Net upward pressure by vacuum; negative if the bottom stays down.", "kPa", "Δp_V"),
            Output("flood_net", "Net upward pressure by flood; negative if the bottom stays down.", "kPa", "Δp_F"),
            Output("level_for_vacuum", "Lowest liquid level against the vacuum.", "m", "H_V"),
            Output("level_for_flood", "Lowest liquid level against the flood.", "m", "H_F"),
            Output("buoyancy_net", "Net force that lifts the whole tank; negative if it stays down.", "kN", "F_B"),
            Output("level_against_floating", "Lowest liquid level that keeps the tank from floating.", "m", "H_B"),
        ),
        formulas=(
            "p_b = ρ·g·t_b, γ = G·ρ_w·g, p_h = p_b + γ·H_in, ρ_w = 1000 kg/m³",
            "p_f = G_out·ρ_w·g·H_out",
            "Δp_V = P_e − p_h, Δp_F = p_f − p_h, η = max(P_e, p_f)/p_h",
            "H_V = max(P_e − p_b, 0)/γ, H_F = max(p_f − p_b, 0)/γ",
            "F_B = (p_f − γ·H_in)·π·D²/4 − W_T, H_B = max(p_f − 4·W_T/(π·D²), 0)/γ",
        ),
        assumptions=(
            "Vacuum and flood do not act at the same time, as API 650 allows if the purchaser asks for nothing else.",
            "Flood water gets under the whole bottom. The tank displaces water up to the flood level.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "If the bottom is lifted, stresses of the bulged plate, of the corner joint and of the shell need their own analysis.",
            "Waves, current and floating debris are not included. Leave some margin on the level.",
        ),
        sources=(
            api650("V.9.1 to V.9.3", "Conditions for vacuum and flood, and the rule for the liquid level (Rule 1)."),
        ),
        related=("mechanical/T-5201", "mechanical/T-5206", "mechanical/T-3001"),
        formula=_formula,
    )
)
