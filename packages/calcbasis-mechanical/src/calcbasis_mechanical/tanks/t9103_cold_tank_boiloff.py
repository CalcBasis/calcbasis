"""mechanical/T-9103 — heat leak and boil-off of a cold flat-bottom tank."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import WATER, optional_zero, plan_area, positive

CALC_ID = "mechanical/T-9103"
DAY = 86400.0


def _temperature(name, text, symbol, **more):
    return Param(name, text, unit="degC", symbol=symbol, hard_min=-273.0, hard_max=100.0, **more)


def _formula(v, ctx):
    d, cold = v["diameter"], v["liquid_temperature"]
    warm = {part: v[f"{part}_temperature"] - cold for part in ("wall", "roof", "bottom")}
    if min(warm.values()) < 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the outside is colder than the liquid.",
            hint="This page is for cold liquids. Check the signs of the temperatures.",
        )
    if v["liquid_height"] > v["shell_height"] * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the liquid stands above the shell.", hint="Check level and shell height."
        )

    def leaks(f):
        """Heat flow in kW through wall, roof and bottom with all insulation f times as thick."""
        t = {part: f * v[f"{part}_insulation"] / 1000.0 for part in warm}
        return (
            2.0
            * math.pi
            * v["wall_conductivity"]
            * v["shell_height"]
            * warm["wall"]
            / math.log1p(2.0 * t["wall"] / d)
            / 1000.0,
            v["roof_conductivity"] * plan_area(d) * warm["roof"] / t["roof"] / 1000.0,
            v["bottom_conductivity"] * plan_area(d) * warm["bottom"] / t["bottom"] / 1000.0,
        )

    mass = WATER * v["specific_gravity"] * plan_area(d) * v["liquid_height"]
    wall, roof, bottom = leaks(1.0)
    total = wall + roof + bottom + v["extra_heat"]
    rate = total / v["latent_heat"]  # kg/s
    result = {
        "boiloff_rate": 100.0 * rate * DAY / mass,
        "boiloff_mass": rate * 3600.0,
        "total_heat": total,
        "wall_heat": wall,
        "roof_heat": roof,
        "bottom_heat": bottom,
        "liquid_mass": mass / 1000.0,
        "daily_loss": rate * DAY / 1000.0,
    }
    if v["target_rate"] is not None:
        allowed = v["target_rate"] / 100.0 * mass / DAY * v["latent_heat"]
        if allowed <= v["extra_heat"]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the extra heat alone boils off more than the target.",
                hint="Lower extra_heat or allow a higher target_rate.",
            )
        low, high = 1e-6, 1.0
        while sum(leaks(high)) + v["extra_heat"] > allowed and high < 1e6:
            high *= 2.0
        for _ in range(200):
            middle = (low + high) / 2.0
            low, high = (middle, high) if sum(leaks(middle)) + v["extra_heat"] > allowed else (low, middle)
        result["insulation_factor"] = high
        if result["boiloff_rate"] > v["target_rate"] * (1.0 + 1e-9):
            ctx.warn("boils_too_fast", f"All insulation must be {high:.3g} times as thick to reach the target.")
    return result


def _insulation(part, sub):
    return (
        positive(f"{part}_insulation", f"Thickness of the insulation of the {part}.", "mm", f"s_{sub}"),
        positive(
            f"{part}_conductivity",
            f"Thermal conductivity of the insulation of the {part}.",
            "W/(m*K)",
            f"k_{sub}",
            hard_max=5.0,
        ),
    )


register(
    Calculation(
        id=CALC_ID,
        name="Boil-off rate of a cold storage tank",
        version="1.0.0",
        summary="Heat that leaks into a flat-bottom tank for cold liquids such as LNG, ammonia or nitrogen through wall, roof and bottom, the part of the liquid that boils off each day, and how much thicker the insulation must be for a target.",
        keywords=(
            "boil-off rate LNG tank",
            "cryogenic tank heat leak",
            "cold tank insulation thickness",
            "boil-off gas per day",
            "ammonia tank boil-off",
            "低温储罐日蒸发率",
            "LNG 储罐蒸发率",
            "低温储罐保冷层厚度",
            "储罐漏热",
        ),
        inputs=(
            positive("diameter", "Inside diameter of the cold tank.", "m", "D"),
            positive("shell_height", "Height of the insulated wall.", "m", "H_s"),
            positive("liquid_height", "Height of the liquid that counts as full.", "m", "H_L"),
            positive("specific_gravity", "Specific gravity of the liquid.", None, "G", hard_max=3.0),
            positive("latent_heat", "Heat of vaporization of the liquid.", "kJ/kg", "r"),
            _temperature("liquid_temperature", "Temperature of the liquid.", "T_L"),
            _temperature("wall_temperature", "Temperature outside the wall, with sun.", "T_w"),
            _temperature("roof_temperature", "Temperature above the roof insulation, with sun.", "T_r"),
            _temperature("bottom_temperature", "Temperature below the bottom insulation.", "T_b"),
            *_insulation("wall", "w"),
            *_insulation("roof", "r"),
            *_insulation("bottom", "b"),
            optional_zero(
                "extra_heat",
                "Other heat: pumps, pipes, supports, ring of the wall.",
                "kW",
                "Q_x",
                "no other heat given",
            ),
            positive("target_rate", "Target for the part that boils off each day.", "percent", "b_t", required=False),
        ),
        outputs=(
            Output("boiloff_rate", "Part of the full tank that boils off each day.", "percent", "b"),
            Output("boiloff_mass", "Vapour each hour.", "kg/hour", "m_v"),
            Output("total_heat", "Total heat into the liquid.", "kW", "Q"),
            Output("wall_heat", "Heat through the wall.", "kW", "Q_w"),
            Output("roof_heat", "Heat through the roof.", "kW", "Q_r"),
            Output("bottom_heat", "Heat through the bottom.", "kW", "Q_b"),
            Output("liquid_mass", "Mass of the full liquid.", "t", "m_L"),
            Output("daily_loss", "Vapour each day.", "t", "m_d"),
            Output("insulation_factor", "Factor on all insulation thicknesses for the target.", "1", "f"),
        ),
        formulas=(
            "Q_w = 2·π·k_w·H_s·(T_w − T_L)/ln(1 + 2·s_w/D)",
            "Q_r = k_r·π/4·D²·(T_r − T_L)/s_r, Q_b = k_b·π/4·D²·(T_b − T_L)/s_b",
            "Q = Q_w + Q_r + Q_b + Q_x, m_v = Q/r, m_L = 1000·G·π/4·D²·H_L",
            "b = m_v·24 h/m_L; f solves b = b_t with s_w, s_r and s_b multiplied by f",
        ),
        assumptions=(
            "All heat that comes in boils liquid at steady state. The vapour leaves at the temperature of the liquid.",
            "The whole wall counts, also above the liquid. Air films and steel plates do not slow the heat. Both are on the safe side.",
        ),
        limitations=(
            "Conductivity changes with temperature, gas and moisture. Use the mean value over the insulation from the maker.",
            "Cold bridges such as anchors, bearing rings and nozzles often add a tenth or more. Put them into the extra heat.",
            "Changes of the air pressure, filling and rollover release more vapour than this. Size the vents for them.",
        ),
        sources=(
            Source(
                title="Heat conduction through plane and cylindrical layers with evaporation",
                publisher="CalcBasis",
                license_status="own_derivation",
                note="Fourier's law and a heat balance of the liquid, checked by numerical integration.",
            ),
        ),
        related=("mechanical/T-9102", "mechanical/P-916", "mechanical/T-9105"),
        formula=_formula,
    )
)
