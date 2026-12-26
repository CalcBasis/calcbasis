"""mechanical/N-3004 — natural ventilation by warm air."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import (
    ALTITUDE,
    GRAVITY,
    NBS_141,
    NPTEL_VENTILATION,
    PRESSURE,
    air_density,
    air_pressure,
    bisect,
    missing,
    own,
    scope_error,
    two_openings,
)

CALC_ID = "mechanical/N-3004"


def _formula(v, ctx):
    pressure = air_pressure(CALC_ID, v, ctx)
    outdoor, height, cd = v["outdoor_temperature"], v["height"], v["discharge"]
    low, high = v["lower_area"], v["upper_area"]
    rho_out = air_density(outdoor, pressure)

    def flow(inside):
        rho_in = air_density(inside, pressure)
        drive = GRAVITY * height * (rho_out - rho_in)
        first, second = (rho_out, rho_in) if drive >= 0.0 else (rho_in, rho_out)
        return two_openings(low, high, cd, first, second, abs(drive)), drive, first

    inside, heat = v["indoor_temperature"], v["heat"]
    if (inside is None) == (heat is None):
        raise missing(CALC_ID, "give either the inside temperature or the heat.", "Leave the other one out.")
    if inside is None:
        gap = lambda t: 1.006 * flow(t)[0] * (t - outdoor) - heat  # noqa: E731
        if gap(outdoor + 300.0) < 0.0:
            raise scope_error(CALC_ID, "the room would be more than 300 K hotter than outdoors.", "Open more area.")
        inside = bisect(gap, outdoor, outdoor + 300.0)
    mass, drive, first = flow(inside)
    if drive == 0.0:
        ctx.warn("no_flow", "Inside and outdoors have the same temperature: no air moves.")
        first_loss = 0.0
    else:
        first_loss = math.copysign(mass**2 / (2.0 * first * (cd * low) ** 2), drive)
    out = {
        "volume_flow": 3600.0 * mass / rho_out,
        "mass_flow": mass,
        "inside_temperature": inside,
        "heat_removed": 1.006 * mass * (inside - outdoor),
        "stack_pressure": drive,
        "lower_pressure": -first_loss,
        "upper_pressure": drive - first_loss,
    }
    if drive != 0.0:
        out["neutral_height"] = height * first_loss / drive
    if v["volume"] is not None:
        out["air_changes"] = out["volume_flow"] / v["volume"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Natural ventilation by the stack effect: air flow and neutral level",
        version="1.0.0",
        summary=(
            "Air that flows by itself through low and high openings of a warm hall, building or shaft, from the "
            "inside temperature or from the heat set free, with the pressures at the openings and the height of "
            "the neutral level."
        ),
        keywords=(
            "stack effect ventilation",
            "natural ventilation",
            "thermal buoyancy ventilation",
            "neutral pressure level",
            "roof vent area",
            "热压通风",
            "自然通风",
            "中和面",
            "烟囱效应",
            "天窗通风",
        ),
        inputs=(
            Param(
                "lower_area",
                "Free area of the lower openings.",
                unit="m**2",
                symbol="A_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "upper_area",
                "Free area of the upper openings.",
                unit="m**2",
                symbol="A_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "height",
                "Height between the middles of the lower and the upper openings.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "outdoor_temperature", "Temperature outdoors.", unit="degC", symbol="t_w", hard_min=-60.0, hard_max=60.0
            ),
            Param(
                "indoor_temperature",
                "Mean temperature of the air inside.",
                unit="degC",
                symbol="t_n",
                hard_min=-40.0,
                hard_max=300.0,
                required=False,
            ),
            Param(
                "heat",
                "Heat that the air has to carry off, instead of the inside temperature.",
                unit="kW",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "discharge",
                "Flow coefficient of the openings.",
                symbol="C_d",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                soft_min=0.4,
                soft_max=0.8,
                range_reason="0.6 to 0.7 for most openings, less with screens or louvres",
                default=0.65,
                default_reason="NBS Handbook 141 gives 0.6 to 0.7",
            ),
            Param(
                "volume",
                "Volume of the room, for the air changes.",
                unit="m**3",
                symbol="V_r",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            PRESSURE,
            ALTITUDE,
        ),
        outputs=(
            Output("volume_flow", "Flow of outdoor air.", "m**3/h", "L_w"),
            Output("mass_flow", "Mass flow.", "kg/s", "m_a"),
            Output("inside_temperature", "Mean temperature inside.", "degC", "t_i"),
            Output("heat_removed", "Heat carried off; negative when the air inside is colder.", "kW", "Q_a"),
            Output("stack_pressure", "Pressure difference by the difference of density.", "Pa", "Δp_s"),
            Output("lower_pressure", "Pressure inside against outdoors at the lower openings.", "Pa", "p_1"),
            Output("upper_pressure", "Pressure inside against outdoors at the upper openings.", "Pa", "p_2"),
            Output("neutral_height", "Height of the neutral level above the middle of the lower openings.", "m", "h_n"),
            Output("air_changes", "Air changes per hour.", "1/h", "n_a"),
        ),
        formulas=(
            "Δp_s = g·H·(ρ_w − ρ_n), ρ = p/(287.05·T)",
            "m_a = √{Δp_s/[1/(2·ρ_1·(C_d·A_1)²) + 1/(2·ρ_2·(C_d·A_2)²)]}",
            "p_1 = −m_a²/[2·ρ_1·(C_d·A_1)²], p_2 = p_1 + Δp_s",
            "h_n = −p_1·H/Δp_s",
            "Q_a = 1.006·m_a·(t_n − t_w)",
            "L_w = 3600·m_a/ρ_w, n_a = L_w/V_r",
        ),
        assumptions=(
            "The air inside has one mean temperature and does not resist the flow.",
            (
                "ρ_1 and ρ_2 are the densities of the air that passes: outdoor air where it enters, room air where it "
                "leaves."
            ),
            "No wind.",
        ),
        limitations=(
            "With a colder room the flow turns round and enters at the top; the formula covers this.",
            "Wind can help or hinder, see mechanical/N-3006.",
            "In high halls the air is warmer at the top. The mean temperature then has to be judged.",
        ),
        sources=(
            NBS_141,
            NPTEL_VENTILATION,
            own(
                "Stack effect with two openings",
                "Hydrostatics of two columns of air and the flow through two openings in series.",
            ),
        ),
        related=(
            "mechanical/N-3005",
            "mechanical/N-3006",
            "mechanical/H-9106",
        ),
        formula=_formula,
    )
)
