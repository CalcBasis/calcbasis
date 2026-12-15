"""mechanical/P-328 — commonly recommended pipe velocities and first-pass pipe diameter."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-328"

ET_WATER = Source(
    title="The Engineering ToolBox: 'Water Systems - Maximum Flow Velocities'",
    license_status="method_cited",
    note="Read 2026-12-15. Velocity ranges by water service, held here as our own list in m/s.",
    url="https://www.engineeringtoolbox.com/flow-velocity-water-pipes-d_385.html",
)
ET_STEAM = Source(
    title="The Engineering ToolBox: 'Recommended Velocities in Steam Systems'",
    license_status="method_cited",
    note="Read 2026-12-15. Saturated, wet and superheated steam velocities.",
    url="https://www.engineeringtoolbox.com/flow-velocity-steam-pipes-d_386.html",
)
ET_FLUIDS = Source(
    title="The Engineering ToolBox: 'Fluid Velocities in Pipes' (typical velocities at low pressure, up to "
    "about 3.5 bar and 10 to 38 °C)",
    license_status="method_cited",
    note="Read 2026-12-15 for air, natural gas, hydrogen, oxygen, lubricating oil and liquid ammonia. These "
    "are rules of thumb collected from practice, not code limits. GB 50316 clause 7.1 and company "
    "standards give their own tables, which were not read.",
    url="https://www.engineeringtoolbox.com/fluid-velocities-pipes-d_1885.html",
)

# service: (low, high) in m/s; low is None where the source gives a single typical value or an upper limit
SERVICES = {
    "water_general": (0.9, 2.4),
    "water_pump_suction": (0.9, 2.4),
    "water_pump_discharge": (1.5, 3.0),
    "cooling_water": (1.5, 2.5),
    "process_water": (1.5, 3.0),
    "boiler_feed_suction": (0.5, 1.0),
    "boiler_feed_discharge": (1.5, 2.5),
    "condensate": (1.0, 2.0),
    "heating_circulation": (1.0, 3.0),
    "tap_water_low_noise": (0.5, 0.7),
    "lubricating_oil": (None, 1.5),
    "liquid_ammonia": (None, 1.8),
    "saturated_steam_high_pressure": (25.0, 40.0),
    "saturated_steam_low_pressure": (30.0, 40.0),
    "superheated_steam": (35.0, 100.0),
    "wet_steam": (None, 25.0),
    "compressed_air_low_pressure": (None, 20.0),
    "natural_gas": (None, 30.0),
    "hydrogen": (None, 20.0),
    "oxygen": (9.0, 20.0),
}
NAMES = tuple(SERVICES)


def _diameter(flow_m3s: float, velocity: float) -> float:
    return math.sqrt(4.0 * flow_m3s / (math.pi * velocity))


def _formula(v, ctx):
    service = v["service"]
    low, high = SERVICES[service]
    out = {"velocity_high": high}
    if low is not None:
        out["velocity_low"] = low
    else:
        ctx.warn(
            "single_value",
            f"The source gives one typical value for {service}, {high:g} m/s, returned as the upper velocity.",
        )
    q = v["volume_flow"]
    if q is not None:
        q /= 3600.0
        out["diameter_min"] = _diameter(q, high) * 1e3
        if low is not None:
            out["diameter_max"] = _diameter(q, low) * 1e3
    d = v["inside_diameter"]
    if d is not None:
        if q is None:
            ctx.warn("no_flow_given", "inside_diameter is ignored because no volume_flow was given.")
        else:
            velocity = 4.0 * q / (math.pi * (d * 1e-3) ** 2)
            out["velocity"] = velocity
            if velocity > high * (1.0 + 1e-12):
                ctx.warn(
                    "above_recommended_velocity",
                    f"The velocity {velocity:.2f} m/s is above the recommended {high:g} m/s for {service}: "
                    "expect more pressure drop, noise and erosion.",
                )
            elif low is not None and velocity < low * (1.0 - 1e-12):
                ctx.warn(
                    "below_recommended_velocity",
                    f"The velocity {velocity:.2f} m/s is below the recommended {low:g} m/s for {service}: the "
                    "pipe is larger than usual.",
                )
    if service == "oxygen":
        ctx.warn(
            "oxygen_velocity_rules",
            "Oxygen velocity limits depend on pressure and material because of ignition risk; follow the "
            "oxygen piping standard of the project, not this range.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Recommended pipe velocity and first-pass diameter",
        version="1.0.0",
        summary=(
            "Commonly recommended velocity range for a pipe service (water, boiler feed, condensate, steam, "
            "air, gas) and, with a flow rate, the inside diameters that keep the velocity in that range. With "
            "a chosen diameter it returns the velocity and says whether it is inside the range."
        ),
        keywords=(
            "recommended velocity",
            "pipe sizing by velocity",
            "economic velocity",
            "pump suction velocity",
            "steam velocity",
            "line sizing",
            "推荐流速",
            "初选管径",
            "经济流速",
        ),
        inputs=(
            Param(
                "service",
                "Pipe service. Water services, lubricating oil and liquid ammonia are liquids; the steam and "
                "gas services are for moderate pressure. No default.",
                kind="choice",
                choices=NAMES,
            ),
            Param(
                "volume_flow",
                "Volume flow at flowing pressure and temperature (for gas and steam: actual, not normal, "
                "volume). Optional, for the diameter.",
                unit="m**3/h",
                symbol="Q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inside_diameter",
                "Inside diameter of a pipe to check. Optional, with volume_flow.",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("velocity_low", "Lower end of the recommended velocity range.", "m/s", "v_low"),
            Output("velocity_high", "Upper end of the recommended velocity range.", "m/s", "v_high"),
            Output("diameter_min", "Inside diameter at the upper velocity: the smallest usual pipe.", "mm", "d_min"),
            Output("diameter_max", "Inside diameter at the lower velocity: the largest usual pipe.", "mm", "d_max"),
            Output("velocity", "Velocity in the pipe given.", "m/s", "v"),
        ),
        formulas=(
            "d_min = √(4·Q/(π·v_high))",
            "d_max = √(4·Q/(π·v_low))",
            "v = 4·Q/(π·d²)",
        ),
        assumptions=(
            "The ranges are rules of thumb for ordinary carbon steel pipe at moderate pressure and temperature.",
            "The pipe runs full, with the volume flow at flowing conditions.",
        ),
        limitations=(
            "A first estimate only. The final size follows from the allowable pressure drop (P-306, P-320), "
            "the available NPSH on pump suction (P-337), noise, erosion (P-430) and cost.",
            "Not for slurries, two-phase flow, flashing condensate, corrosive or erosive fluids, plastic or "
            "lined pipe, which have their own limits.",
            "Project and company standards take precedence; national codes such as GB 50316 give their own "
            "tables, not reproduced here.",
        ),
        sources=(ET_WATER, ET_STEAM, ET_FLUIDS),
        related=("mechanical/P-302", "mechanical/P-306", "mechanical/P-320", "mechanical/P-430"),
        formula=_formula,
    )
)
