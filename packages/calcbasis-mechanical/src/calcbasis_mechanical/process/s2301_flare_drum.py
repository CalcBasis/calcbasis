"""mechanical/S-2301 — horizontal flare knock-out drum."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import (
    DRAG_CORRELATION,
    FLARE_DRUM,
    GAS_DENSITY,
    GAS_FLOW,
    GAS_VISCOSITY,
    LIQUID_DENSITY,
    MECHANICS,
    diameter_for_velocity,
    liquid_heavier,
    positive,
    segment_area,
    terminal_velocity,
)

CALC_ID = "mechanical/S-2301"


def _level(diameter, area):
    """Depth of the segment with the given area, by bisection."""
    low, high = 0.0, diameter
    for _ in range(100):
        mid = 0.5 * (low + high)
        if segment_area(diameter, mid) < area:
            low = mid
        else:
            high = mid
    return 0.5 * (low + high)


def _formula(v, ctx):
    rho, mu = v["gas_density"], v["gas_viscosity"] / 1000.0
    liquid_heavier(CALC_ID, v["liquid_density"], rho)
    d, length = v["drum_diameter"] / 1000.0, v["drum_length"] / 1000.0
    start = v["start_level"] / 1000.0
    full = math.pi * d * d / 4.0
    gain = v["relief_liquid"] * v["holdup_time"] / 60.0
    wet = (segment_area(d, start) if start < d else full) + gain / length
    if wet >= full * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the liquid fills the drum. No result is returned.",
            hint="Take a larger drum, a shorter time or a lower start level.",
        )
    level = _level(d, wet) if wet > 0.0 else 0.0
    height, delta = d - level, v["liquid_density"] - rho
    flow = v["gas_flow"] / 3600.0 / v["gas_paths"]
    path = length / v["gas_paths"]
    speed = flow / (full - wet)
    fall, _ = terminal_velocity(v["droplet_diameter"] * 1e-6, delta, rho, mu, CALC_ID)
    stay, drop = path / speed, height / fall
    smallest, _ = diameter_for_velocity(height / stay, delta, rho, mu, CALC_ID)
    if drop > stay * (1.0 + 1e-9):
        ctx.warn("droplets_escape", "Droplets of this size leave with the gas before they reach the liquid.")
    return {
        "time_ratio": stay / drop,
        "liquid_level": level * 1000.0,
        "vapor_height": height * 1000.0,
        "relief_volume": gain,
        "gas_velocity": speed,
        "settling_velocity": fall,
        "settling_time": drop,
        "gas_residence_time": stay,
        "smallest_droplet": smallest * 1e6,
        "maximum_gas_flow": v["gas_flow"] * stay / drop,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Horizontal flare knock-out drum",
        version="1.0.0",
        summary=(
            "Whether a horizontal knock-out drum before a flare still catches droplets of 300 to 600 µm after a "
            "relief case has filled part of it with liquid. With the level, the free height and the smallest "
            "droplet caught."
        ),
        keywords=(
            "flare knock-out drum",
            "flare KO drum",
            "horizontal knock-out drum",
            "relief liquid holdup",
            "blowdown drum flare",
            "火炬分液罐",
            "火炬气分液罐",
            "放空分液罐",
            "分液罐尺寸",
            "火炬分液罐液位",
        ),
        inputs=(
            GAS_FLOW,
            GAS_DENSITY,
            GAS_VISCOSITY,
            LIQUID_DENSITY,
            positive("droplet_diameter", "Droplet that must be caught. For flares 300 to 600 µm are usual.", "um", "d"),
            positive("drum_diameter", "Inside diameter of the drum.", "mm", "D"),
            positive(
                "drum_length",
                "Length of the cylinder between inlet and outlet; with an inlet at each end, between the inlets.",
                "mm",
                "L",
            ),
            Param(
                "relief_liquid",
                "Liquid that comes with the gas in the relief case.",
                unit="m**3/h",
                symbol="Q_l",
                hard_min=0.0,
            ),
            Param(
                "holdup_time",
                "Time for which the drum must take up this liquid; 20 to 30 min are usual.",
                unit="min",
                symbol="t_h",
                hard_min=0.0,
            ),
            Param(
                "start_level",
                "Level at the start, from drains and earlier reliefs.",
                unit="mm",
                symbol="h_0",
                required=False,
                default=0.0,
                default_reason="empty drum",
                hard_min=0.0,
            ),
            Param(
                "gas_paths",
                "Streams into which the gas is split: 2 with an inlet at each end and the outlet in the middle.",
                unit="1",
                symbol="z",
                whole=True,
                required=False,
                default=1,
                default_reason="gas flows from end to end",
                hard_min=1,
                hard_max=2,
            ),
        ),
        outputs=(
            Output(
                "time_ratio", "Time of the gas in the drum over the settling time. It must be at least 1.", "1", "x_t"
            ),
            Output("liquid_level", "Level at the end of the relief.", "mm", "h_l"),
            Output("vapor_height", "Free height above it.", "mm", "h_v"),
            Output("relief_volume", "Liquid taken up.", "m**3", "V_l"),
            Output("gas_velocity", "Velocity of the gas above the liquid.", "m/s", "v_g"),
            Output("settling_velocity", "Settling velocity of the droplet.", "m/s", "w"),
            Output("settling_time", "Time to fall from the top to the liquid.", "s", "t_s"),
            Output("gas_residence_time", "Time of the gas between inlet and outlet.", "s", "t_g"),
            Output("smallest_droplet", "Smallest droplet that is caught completely.", "um", "d_c"),
            Output("maximum_gas_flow", "Gas flow at which the droplet is just caught.", "m**3/h", "Q_max"),
        ),
        formulas=(
            "V_l = Q_l·t_h, A_l = S(h_0) + V_l/L, with S(h) the area of the circle below the level h",
            "S(h_l) = A_l solved for the level, h_v = D − h_l",
            "v_g = (Q_g/z)/(π·D²/4 − A_l)",
            "w from the balance of weight and drag, with C_D after Clift and Gauvin",
            "t_s = h_v/w, t_g = L/(z·v_g), x_t = t_g/t_s",
            "d_c from the same balance with w = h_v/t_g; Q_max = Q_g·x_t",
        ),
        assumptions=(
            ("The gas flows evenly above the liquid. The liquid of the heads is left out, which is on the safe side."),
            ("The highest level comes together with the largest gas flow."),
        ),
        limitations=(
            (
                "The usual droplet size and time are those that a guide attributes to API 521. The standard "
                "itself was not read; use the edition of your project."
            ),
            ("Foam, slugs and waves need more free height."),
            ("The radiation and the backpressure of the flare are not covered."),
        ),
        sources=(
            FLARE_DRUM,
            DRAG_CORRELATION,
            MECHANICS,
        ),
        related=(
            "mechanical/S-2101",
            "mechanical/S-1103",
            "mechanical/S-1201",
        ),
        formula=_formula,
    )
)
