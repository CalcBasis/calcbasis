"""mechanical/P-626 — wind load on a pipe."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-626"

DRAG = Source(
    title="Wind force on a cylinder from the velocity pressure and a force coefficient",
    license_status="public_domain",
    note="q = ρ·V²/2 (0.613·V² N/m² for air of 1.225 kg/m³) and force per unit length w = q·k·C_f·D. Wind codes "
    "such as ASCE 7 and GB 50009 build the design pressure from a basic wind speed with exposure, "
    "topography, directionality and gust factors and tabulate C_f for round sections; those tables were not "
    "read and are not reproduced. The combined factor k and the force coefficient are inputs.",
)


def _formula(v, ctx):
    q = 0.5 * v["air_density"] * v["design_wind_speed"] ** 2
    pressure = q * v["pressure_factor"]
    per_length = pressure * v["force_coefficient"] * v["outside_diameter"] * 1e-3
    out = {"velocity_pressure": q, "design_pressure": pressure, "wind_load_per_length": per_length}
    if v["span"] is not None:
        out["wind_load_on_span"] = per_length * v["span"] / 1e3
    if v["weight_per_length"] is not None:
        out["wind_to_weight_ratio"] = per_length / v["weight_per_length"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wind load on a pipe",
        version="1.0.0",
        summary=(
            "Horizontal wind force per unit length on an exposed pipe, w = q·k·C_f·D, from the velocity "
            "pressure q = ρ·V²/2, a combined exposure and gust factor and a force coefficient, with the force "
            "on a span and its ratio to the pipe weight."
        ),
        keywords=(
            "pipe wind load",
            "wind force on pipe",
            "velocity pressure",
            "force coefficient cylinder",
            "occasional load wind piping",
            "管道风载荷",
            "风压",
            "体型系数",
        ),
        inputs=(
            Param(
                "design_wind_speed",
                "Wind speed for design at the height of the pipe, from the wind code for the site.",
                unit="m/s",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=100.0,
                range_reason="design wind speeds lie below about 90 m/s even in hurricane regions; check the unit.",
            ),
            Param(
                "outside_diameter",
                "Outside diameter exposed to the wind, over insulation and cladding.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "force_coefficient",
                "Force (drag, shape) coefficient of the pipe. About 0.7 is commonly used for a smooth round pipe "
                "at design wind speeds and 1.2 for rough surfaces or small diameters at low speed; take it "
                "from the wind code. No default.",
                symbol="C_f",
                hard_min=0.3,
                hard_max=2.0,
            ),
            Param(
                "pressure_factor",
                "Product of the code factors that turn the velocity pressure at the given speed into the "
                "design pressure: exposure or height, topography, directionality and gust factors.",
                symbol="k",
                default=1.0,
                default_reason="the given wind speed is taken to be the design gust speed at pipe height, with "
                "all code factors already in it",
                hard_min=0.1,
                hard_max=5.0,
            ),
            Param(
                "air_density",
                "Density of the air.",
                unit="kg/m**3",
                symbol="ρ",
                default=1.225,
                default_reason="standard air at sea level and 15 °C, the basis of the 0.613·V² in wind codes",
                hard_min=0.5,
                hard_max=1.6,
            ),
            Param(
                "span",
                "Length of pipe carried by one support or guide. Optional: gives the wind force on it.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "weight_per_length",
                "Weight of the pipe per unit length. Optional: gives the ratio of wind load to weight.",
                unit="N/m",
                symbol="w_g",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("wind_load_per_length", "Horizontal wind force per unit length.", "N/m", "w"),
            Output("wind_load_on_span", "Wind force on the given span.", "kN", "F"),
            Output("velocity_pressure", "Velocity pressure ρ·V²/2.", "Pa", "q"),
            Output("design_pressure", "Velocity pressure times the combined factor.", "Pa", "q_d"),
            Output("wind_to_weight_ratio", "Wind load over pipe weight.", "1", "w/w_g"),
        ),
        formulas=(
            "q = ρ·V²/2",
            "q_d = k·q",
            "w = q_d·C_f·D",
            "F = w·L",
        ),
        assumptions=(
            "The wind blows at right angles to a single pipe, uniformly along it.",
            "The force is static; the gust effect is in the combined factor.",
        ),
        limitations=(
            "Pipes side by side on a rack shield one another; rack codes of practice give a combined width or "
            "shielding rule, which is not applied here.",
            "Vortex shedding and wind-induced vibration of long spans are not checked; see mechanical/P-628 "
            "for the natural frequency.",
            "Wind is an occasional load: combine it with sustained loads and compare with the code's "
            "occasional-load allowable, which is not done here.",
        ),
        sources=(DRAG,),
        related=("mechanical/P-628", "mechanical/P-704", "mechanical/P-606"),
        formula=_formula,
    )
)
