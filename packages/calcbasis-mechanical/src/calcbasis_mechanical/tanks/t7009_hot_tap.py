"""mechanical/T-7009 — hot tap on a tank shell in service (API 653)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import DIAMETER, GRAVITY, WATER, positive
from ._inservice import (
    CONTENTS,
    FOOT,
    HOOP,
    INCH,
    INSPECTOR,
    LOW_STRESS,
    OTHER_EDITIONS,
    PASSED,
    api653,
    exemption_temperature,
    shell_stress,
    yes_no,
)

CALC_ID = "mechanical/T-7009"
SIZES = ((6.0, 3.0 / 16.0), (8.0, 0.25), (14.0, 0.375), (18.0, 0.5))


def _formula(v, ctx):
    size, t, d, head = v["nominal_size"], v["shell_thickness"], v["diameter"], v["liquid_height"]
    if size > 18.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: API 653 covers hot taps up to NPS 18, not NPS {size:g}.",
            hint="Take the tank out of service for a larger opening.",
        )
    needed = exemption_temperature(t)
    restricted = v["tough_steel"] == "no" and needed is not None and v["metal_temperature"] < needed - 1e-9
    smallest = next(plate for largest, plate in SIZES if size <= largest) * INCH
    stress = shell_stress(d, head, v["specific_gravity"], t)
    highest = LOW_STRESS * t / (HOOP * d * v["specific_gravity"])
    spacing = math.sqrt(d * 1000.0 / 2.0 * t)
    failed = []
    if head < 3.0 * FOOT * (1.0 - 1e-9):
        failed.append(("liquid_too_low", "At least 0.91 m of liquid has to stand above the hot tap."))
    if restricted:
        if size > 4.0:
            failed.append(("nozzle_too_large", "In thick, cold steel of unknown toughness NPS 4 is the limit."))
        if stress >= LOW_STRESS:
            failed.append(("stress_too_high", f"Lower the liquid to less than {highest:.3g} m above the hot tap."))
        if highest <= 3.0 * FOOT:
            ctx.warn("no_level_fits", "No liquid level meets both limits. Do not hot tap this shell.")
    elif t < smallest * (1.0 - 1e-9):
        failed.append(("shell_too_thin", f"NPS {size:g} needs a shell of {smallest:.4g} mm."))
    if v["weld_distance"] is not None and v["weld_distance"] < spacing * (1.0 - 1e-9):
        failed.append(("too_close", f"Keep {spacing:.0f} mm between the welds of this and the next nozzle."))
    for code, text in failed:
        ctx.warn(code, text)
    out = {
        "acceptable": 0.0 if failed else 1.0,
        "rule_set": 2.0 if restricted else 1.0,
        "spacing": spacing,
        "shell_stress": stress,
        "test_pressure": 1.5 * v["specific_gravity"] * WATER * GRAVITY * head / 1000.0,
    }
    if restricted:
        out["highest_liquid"] = highest
    else:
        out["minimum_shell"] = smallest
    return out


register(
    Calculation(
        id=CALC_ID,
        name="API 653 hot tap on a storage tank",
        version="1.0.0",
        summary=(
            "Checks a hot tap on the shell of a full storage tank: smallest shell plate for the nozzle, liquid level above it, "
            "distance to other nozzles and the limits for steel of unknown toughness."
        ),
        keywords=(
            "hot tap tank shell",
            "API 653 hot tapping",
            "nozzle on tank in service",
            "minimum shell thickness hot tap",
            "储罐带压开孔",
            "不停产开孔",
            "罐壁动火开孔",
        ),
        inputs=(
            Param(
                "nominal_size",
                "Nominal pipe size of the connection, for example 6 for NPS 6 (DN 150).",
                symbol="NPS",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            DIAMETER,
            positive("shell_thickness", "Measured shell thickness at the hot tap.", "mm", "t"),
            positive("liquid_height", "Liquid above the hot tap during the work.", "m", "H"),
            CONTENTS,
            Param(
                "metal_temperature",
                "Lowest design metal temperature of the shell.",
                unit="degC",
                symbol="T_m",
                hard_min=-100.0,
                hard_max=260.0,
            ),
            yes_no("tough_steel", "Is the toughness of the shell steel proven?", "no", "unknown steel"),
            positive("weld_distance", "Distance between the toes of the welds to the next nozzle.", "mm", "s", False),
        ),
        outputs=(
            PASSED,
            Output(
                "rule_set",
                "1 = table for normal steel, 2 = limits for thick, cold steel of unknown toughness.",
                "1",
                "r",
            ),
            Output("minimum_shell", "Smallest shell plate for this connection.", "mm", "t_min"),
            Output("highest_liquid", "Liquid above the hot tap has to stay below this height.", "m", "H_7"),
            Output("spacing", "Smallest distance between the toes of the welds.", "mm", "s_min"),
            Output("shell_stress", "Stress in the shell at the hot tap.", "MPa", "σ"),
            Output("test_pressure", "Pressure test of nozzle and valve before the cut.", "kPa", "p_t"),
        ),
        formulas=(
            "t_min = 4.76 mm to NPS 6, 6.35 mm to NPS 8, 9.53 mm to NPS 14, 12.7 mm to NPS 18",
            "s_min = √(R·t), R = D/2",
            "σ = 4.90·H·D·G/t, D and H in m, t in mm; H ≥ 0.914 m",
            "Unknown steel, t > 12.7 mm and colder than Figure 5-2: NPS ≤ 4, σ < 48.3 MPa, H_7 = 48.3·t/(4.90·D·G)",
            "p_t = 1.5·G·ρ_w·g·H, ρ_w = 1000 kg/m³",
        ),
        assumptions=(
            "Radial nozzle with a reinforcing plate at least as thick as the shell.",
            "Figure 5-2 is read from the printed curve, to about 0.6 °C.",
        ),
        limitations=(
            OTHER_EDITIONS,
            INSPECTOR,
            "Never in the vapour space, on the roof, on laminated or badly pitted plate, or where welding heat causes cracking.",
            "Does not cover the reinforcement, the hot work permit, burn-through or the procedure of API 2201.",
        ),
        sources=(api653("9.14 and Figure 5-2", "Plate for each size, limits for unknown steel, spacing, test."),),
        related=("mechanical/T-7007", "mechanical/T-7001", "mechanical/T-2001"),
        formula=_formula,
    )
)
