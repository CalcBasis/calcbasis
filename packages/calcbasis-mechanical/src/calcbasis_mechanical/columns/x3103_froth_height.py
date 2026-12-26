"""mechanical/X-3103 — froth height and clear liquid on a sieve tray (Bennett)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import positive, scope_error, value_error
from ._froth import BENNETT_NOTE, clear_liquid, froth_density, handbook

CALC_ID = "mechanical/X-3103"


BENNETT = handbook("Equations 14.3 to 14.8 with their units. " + BENNETT_NOTE)


def _formula(v, ctx):
    if v["liquid_density"] <= v["vapor_density"]:
        raise value_error(CALC_ID, "the liquid must be denser than the vapour.", "Check the densities.")
    speed, flow = v["vapor_flow"] / 3600.0 / v["active_area"], v["liquid_flow"] / 3600.0
    factor, density = froth_density(speed, v["vapor_density"], v["liquid_density"])
    if density < 0.01:
        raise scope_error(CALC_ID, "at this vapour velocity no froth stays on the tray.", "Take more active area.")
    liquid = clear_liquid(density, flow, v["weir_length"], v["weir_height"] / 1000.0)
    froth = liquid / density
    out = {
        "clear_liquid": 1000.0 * liquid,
        "froth_height": 1000.0 * froth,
        "froth_density": density,
        "capacity_factor": factor,
        "pressure_loss": v["liquid_density"] * 9.80665 * liquid,
        "liquid_time": v["active_area"] * liquid / flow,
        "vapor_time": (froth - liquid) / speed,
    }
    if v["tray_spacing"] is not None:
        out["space_use"] = 100000.0 * froth / v["tray_spacing"]
        if out["space_use"] >= 100.0:
            ctx.warn("froth_to_tray", "The froth reaches the tray above: the tray floods.")
        elif out["space_use"] > 60.0:
            ctx.warn("little_room", "The froth fills more than 60 % of the tray spacing; expect entrainment.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Froth height and clear liquid on a sieve tray (Bennett)",
        version="1.0.0",
        summary=(
            "How much liquid stands on a sieve tray and how high the froth rises, from the vapour velocity, the "
            "weir and the liquid flow, with the pressure loss through the liquid."
        ),
        keywords=(
            "froth height sieve tray",
            "clear liquid height",
            "froth density",
            "aeration of tray liquid",
            "Bennett Agrawal Cook",
            "泡沫层高度",
            "清液层高度",
            "有效清液层",
            "泡沫密度",
            "Bennett 塔板",
        ),
        inputs=(
            positive("vapor_flow", "Vapour flow at the pressure and temperature of the tray.", "m**3/h", "Q_v"),
            positive("liquid_flow", "Liquid flow over the tray.", "m**3/h", "Q_l"),
            positive("vapor_density", "Density of the vapour on the tray.", "kg/m**3", "ρ_v"),
            positive("liquid_density", "Density of the liquid on the tray.", "kg/m**3", "ρ_l"),
            positive("active_area", "Active area of the tray, between the downcomers.", "m**2", "A_a"),
            positive("weir_length", "Length of the outlet weir.", "m", "l_w"),
            positive("weir_height", "Height of the outlet weir above the tray.", "mm", "h_w", hard_max=1000.0),
            positive("tray_spacing", "Distance to the tray above.", "mm", "H_t", required=False),
        ),
        outputs=(
            Output("clear_liquid", "Height of the liquid without vapour.", "mm", "h_L"),
            Output("froth_height", "Height of the froth.", "mm", "h_F"),
            Output("froth_density", "Height of clear liquid over height of froth.", "1", "φ_e"),
            Output("capacity_factor", "Capacity factor of the active area.", "m/s", "K_s"),
            Output("pressure_loss", "Pressure loss through the liquid.", "Pa", "Δp_L"),
            Output("liquid_time", "Time of the liquid on the tray.", "s", "t_L"),
            Output("vapor_time", "Time of the vapour in the froth.", "s", "t_V"),
            Output("space_use", "Height of the froth over the tray spacing.", "%", "η_H"),
        ),
        formulas=(
            "u_a = Q_v/A_a, K_s = u_a·√[ρ_v/(ρ_l − ρ_v)]",
            "φ_e = exp[−4.257·K_s^0.91], K_s in ft/s",
            "h_L = φ_e·{h_w + C_l·[Q_l/(l_w·φ_e)]^(2/3)}, C_l = 0.362 + 0.317·exp(−3.5·h_w), in inch and gal/min",
            "h_F = h_L/φ_e",
            "Δp_L = ρ_l·g·h_L",
            "t_L = A_a·h_L/Q_l, t_V = (h_F − h_L)/u_a",
            "η_H = 100·h_F/H_t",
        ),
        assumptions=("Sieve tray with a straight weir and the froth regime.",),
        limitations=(
            "At high vapour and low liquid loads the tray sprays; then no froth height exists.",
            "The holes and the surface tension do not enter; the loss through the holes comes on top.",
        ),
        sources=(BENNETT,),
        related=(
            "mechanical/S-4004",
            "mechanical/S-4006",
            "mechanical/X-3204",
            "mechanical/X-3302",
        ),
        formula=_formula,
    )
)
