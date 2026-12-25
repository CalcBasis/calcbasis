"""mechanical/K-5205 — tie rod of a tower crane as a strut, with its pin."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-5205"


def _formula(v, ctx):
    span, force = v["length"], v["axial_force"]
    young = v["elastic_modulus"] * 1e6  # kN/m²
    area, inertia, modulus = v["area"] * 1e-4, v["inertia"] * 1e-8, v["section_modulus"] * 1e-6
    euler = math.pi**2 * young * inertia / span**2
    if force >= euler:
        raise CalcError("out_of_scope", f"{CALC_ID}: the force is above the buckling load.", hint="Use a stiffer rod.")
    down = area * 7.85 * GRAVITY * v["weight_factor"]
    line = math.hypot(down, v["wind_load"])
    side = line * span**2 / 8.0
    offset = (v["bow"] + v["pin_offset"]) / 1000.0
    grow = 1.0 / (1.0 - force / euler)
    moment = grow * (side + force * offset)
    press = force / area / 1000.0 + moment / modulus / 1000.0
    pull = force / area / 1000.0 + (side + force * v["pin_offset"] / 1000.0) / modulus / 1000.0
    out = {
        "stress": press,
        "tension_stress": pull,
        "buckling_load": euler,
        "safety": euler / force,
        "slenderness": span / math.sqrt(inertia / area),
        "moment": moment,
        "sag": 5.0 * down * span**4 / (384.0 * young * inertia) * 1000.0,
        "weight": down * span,
        "utilization": 100.0 * max(press, pull) / v["permissible_stress"],
    }
    if v["pin_diameter"] is not None:
        if v["middle_plate"] is None or v["side_plate"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the pin needs both plate thicknesses.",
                hint="Enter middle_plate and side_plate.",
            )
        pin, mid, out_plate = v["pin_diameter"], v["middle_plate"], v["side_plate"]
        bend = force * (mid + 2.0 * out_plate + 4.0 * v["gap"]) / 8.0  # kN·mm
        out |= {
            "pin_shear": 1000.0 * force / (2.0 * math.pi * pin**2 / 4.0),
            "pin_bending": 1000.0 * bend / (math.pi * pin**3 / 32.0),
            "hole_pressure": 1000.0 * force / (pin * min(mid, 2.0 * out_plate)),
        }
    if out["utilization"] > 100.0 * (1.0 + 1e-9):
        ctx.warn("overloaded", "The stress is above the permissible stress.")
    if out["slenderness"] > v["slenderness_limit"] * (1.0 + 1e-9):
        ctx.warn("too_slender", "The rod is more slender than the limit.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tower crane tie rod as a strut",
        version="1.0.0",
        summary="Stress, buckling safety and sag of a long rod between a tower crane mast and a building, with its own weight, wind, a bow and an offset pin, and the shear, bending and pressure of the pin.",
        keywords=(
            "tower crane tie rod buckling",
            "wall tie strut own weight sag",
            "long tie bar tower crane slenderness",
            "tie rod pin shear bearing crane",
            "塔吊 附着杆 稳定",
            "附墙杆 长细比 自重",
            "超长附着杆 销轴 验算",
        ),
        inputs=(
            positive("length", "Length between the pins.", "m", "l"),
            positive("axial_force", "Rod force. The page checks it as compression and as tension.", "kN", "N"),
            positive("area", "Area of the rod.", "cm**2", "A"),
            positive("inertia", "Smallest second moment of area.", "cm**4", "I"),
            positive("section_modulus", "Section modulus for the same axis.", "cm**3", "W"),
            Param(
                "weight_factor",
                "Weight of the whole rod over the weight of its area, for lacing, plates and screws.",
                unit="1",
                symbol="k_w",
                default=1.1,
                default_reason="example, 10 percent for ends and screws",
                hard_min=1.0,
            ),
            optional_zero("wind_load", "Wind on the rod per metre.", "kN/m", "q_w", "sheltered"),
            optional_zero("bow", "Bow of the rod.", "mm", "e_0", "straight rod"),
            optional_zero(
                "pin_offset", "Distance of the pins from the axis of the rod.", "mm", "e_1", "pins on the axis"
            ),
            positive("permissible_stress", "Permissible stress.", "MPa", "σ_a"),
            positive(
                "slenderness_limit",
                "Largest slenderness.",
                "1",
                "λ_a",
                default=150.0,
                default_reason="example, enter the value of your code",
            ),
            positive("elastic_modulus", "Elastic modulus.", "GPa", "E", default=206.0, default_reason="steel"),
            positive("pin_diameter", "Diameter of the pin.", "mm", "d", required=False),
            positive("middle_plate", "Thickness of the plate in the middle.", "mm", "t_m", required=False),
            positive("side_plate", "Thickness of each outer plate.", "mm", "t_s", required=False),
            optional_zero("gap", "Gap between the plates on each side.", "mm", "c", "no gap"),
        ),
        outputs=(
            Output("stress", "Largest stress for compression.", "MPa", "σ_c"),
            Output("tension_stress", "Largest stress for tension.", "MPa", "σ_t"),
            Output("utilization", "Larger one in percent of the permissible stress.", "percent", "η"),
            Output("buckling_load", "Buckling load.", "kN", "N_E"),
            Output("safety", "Buckling load over rod force.", "1", "ν"),
            Output("slenderness", "Slenderness.", "1", "λ"),
            Output("moment", "Moment at the middle for compression.", "kN*m", "M"),
            Output("sag", "Sag from the own weight alone.", "mm", "f"),
            Output("weight", "Weight of the rod.", "kN", "G"),
            Output("pin_shear", "Shear stress in the pin.", "MPa", "τ_p"),
            Output("pin_bending", "Bending stress in the pin.", "MPa", "σ_p"),
            Output("hole_pressure", "Largest pressure on a hole.", "MPa", "p"),
        ),
        formulas=(
            "q = √[(k_w·ρ·A·g)² + q_w²], ρ = 7850 kg/m³, M_0 = q·l²/8",
            "N_E = π²·E·I/l², ν = N_E/N, λ = l/√(I/A)",
            "M = [M_0 + N·(e_0 + e_1)]/(1 − N/N_E)",
            "σ_c = N/A + M/W, σ_t = N/A + (M_0 + N·e_1)/W, η = max(σ_c, σ_t)/σ_a",
            "f = 5·k_w·ρ·A·g·l⁴/(384·E·I), G = k_w·ρ·A·g·l",
            "τ_p = 2·N/(π·d²), p = N/(d·min(t_m, 2·t_s))",
            "σ_p = 32·M_p/(π·d³), M_p = N·(t_m + 2·t_s + 4·c)/8",
        ),
        assumptions=(
            "The rod has the same section over its length, and its pins turn freely.",
            "Weight, wind, bow and offset add up at the middle of the rod.",
            "The pin sits between two outer plates and one in the middle.",
        ),
        limitations=(
            "For a laced rod, use the section of the chords together, and check the lacing and one chord on their own.",
            "Lying pins let the rod turn up and down only. For the other direction the ends can be stiffer.",
            "Screws for the length are often the weakest part. Check them at the thread.",
            "Codes add load factors and buckling curves. This page is mechanics only.",
        ),
        sources=(STATICS,),
        related=(
            "mechanical/K-5203",
            "mechanical/K-5204",
            "mechanical/K-5201",
            "mechanical/K-5207",
        ),
        formula=_formula,
    )
)
