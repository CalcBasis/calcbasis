"""mechanical/T-9301 — wall and floor pressures in a steel bin (IS 9178 Part 1, Janssen)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import GRAVITY, positive

CALC_ID = "mechanical/T-9301"
IS9178 = Source(
    title="IS 9178 (Part 1), Criteria for design of steel bins for storage of bulk materials: general requirements and assessment of loads",
    publisher="Bureau of Indian Standards",
    license_status="method_cited",
    year=1979,
    section="5.4 and 6.2",
    url="https://law.resource.org/pub/in/bis/S03/is.9178.1.1979.pdf",
    note="Janssen pressures with other friction and pressure ratios for filling and emptying.",
)
# Wall friction angle over internal friction angle and pressure ratio, each for filling and emptying (Table 3).
MATERIALS = {
    "granular": (0.75, 0.6, 0.5, 1.0),
    "powder": (1.0, 1.0, 0.5, 0.7),
    "wheat_flour": (0.75, 0.75, 0.5, 0.7),
}


def _formula(v, ctx):
    d, depth, height = v["diameter"], v["depth"], v["fill_height"]
    if depth > height * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the point lies below the vertical wall.",
            hint="depth is measured down from the levelled surface and ends at fill_height.",
        )
    wall_fill, wall_empty, ratio_fill, ratio_empty = MATERIALS[v["material"]]
    weight = v["bulk_density"] * GRAVITY / 1000.0
    radius = d / 4.0
    mu_f = math.tan(math.radians(wall_fill * v["friction_angle"]))
    mu_e = math.tan(math.radians(wall_empty * v["friction_angle"]))
    z_f, z_e = radius / (mu_f * ratio_fill), radius / (mu_e * ratio_empty)
    grow_f, grow_e = 1.0 - math.exp(-depth / z_f), 1.0 - math.exp(-depth / z_e)
    most = weight * radius
    side_f, side_e = most / mu_f * grow_f, most / mu_e * grow_e
    drag_f = most * (depth - z_f * grow_f)
    drag_e = most * (depth - z_e * grow_e)
    area = math.pi * d**2 / 4.0
    whole = weight * height * area
    floor = whole if height / d <= 2.0 else most / (mu_f * ratio_fill) * (1.0 - math.exp(-height / z_f)) * area
    return {
        "side_pressure": max(side_f, side_e),
        "side_pressure_filling": side_f,
        "side_pressure_emptying": side_e,
        "vertical_pressure": most / (mu_f * ratio_fill) * grow_f,
        "friction_stress": most * max(grow_f, grow_e),
        "wall_load": max(drag_f, drag_e),
        "hoop_force": max(side_f, side_e) * d / 2.0,
        "floor_load": floor,
        "content_weight": whole,
        "depth_filling": z_f,
        "depth_emptying": z_e,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Silo wall pressure by Janssen (IS 9178)",
        version="1.0.0",
        summary="Side pressure, vertical pressure, wall friction and floor load from grain or powder in a steel silo, for filling and emptying, by the Janssen equation with the values of IS 9178 Part 1.",
        keywords=(
            "Janssen equation silo",
            "silo wall pressure IS 9178",
            "steel bin load bulk material",
            "grain silo pressure",
            "hopper bin floor load",
            "Janssen 公式",
            "筒仓侧压力",
            "料仓壁压",
            "粮仓压力",
        ),
        inputs=(
            positive("diameter", "Inside diameter, or side of a square bin.", "m", "D"),
            positive("fill_height", "Height of the material above the hopper.", "m", "h"),
            positive("depth", "Depth of the point below the levelled surface.", "m", "z"),
            positive("bulk_density", "Bulk density of the material.", "kg/m**3", "W"),
            Param(
                "friction_angle",
                "Angle of internal friction of the material.",
                unit="deg",
                symbol="φ",
                hard_min=5.0,
                hard_max=60.0,
            ),
            Param(
                "material",
                "Granular (mean grain 0.2 mm or more), powder (below 0.06 mm) or wheat flour.",
                kind="choice",
                choices=("granular", "powder", "wheat_flour"),
            ),
        ),
        outputs=(
            Output("side_pressure", "Largest pressure on the wall at this depth.", "kPa", "P_h"),
            Output("side_pressure_filling", "Pressure on the wall while filling.", "kPa", "P_h,f"),
            Output("side_pressure_emptying", "Pressure on the wall while emptying.", "kPa", "P_h,e"),
            Output("vertical_pressure", "Vertical pressure in the material at this depth.", "kPa", "P_v"),
            Output("friction_stress", "Friction stress on the wall at this depth.", "kPa", "P_w"),
            Output("wall_load", "Vertical load in one metre of wall down to this depth.", "kN/m", "N_w"),
            Output("hoop_force", "Hoop force per height in a round wall.", "kN/m", "N_h"),
            Output("floor_load", "Load on the hopper or floor of a round silo.", "kN", "F_b"),
            Output("content_weight", "Weight of all the material above the hopper, round silo.", "kN", "G_t"),
            Output("depth_filling", "Depth scale while filling.", "m", "Z_0f"),
            Output("depth_emptying", "Depth scale while emptying.", "m", "Z_0e"),
        ),
        formulas=(
            "R = D/4, μ = tan(δ); granular: δ = 0.75·φ filling and 0.6·φ emptying, λ = 0.5 and 1.0; powder: δ = φ, λ = 0.5 and 0.7; flour: δ = 0.75·φ, λ = 0.5 and 0.7",
            "Z_0f = R/(μ_f·λ_f), Z_0e = R/(μ_e·λ_e)",
            "P_h,f = W·g·R/μ_f·(1 − e^(−z/Z_0f)), P_h,e = W·g·R/μ_e·(1 − e^(−z/Z_0e)), P_h = max(P_h,f, P_h,e)",
            "P_v = W·g·R/(μ_f·λ_f)·(1 − e^(−z/Z_0f)), P_w = W·g·R·(1 − e^(−z/Z_0)), larger of the two states",
            "N_w = W·g·R·[z − Z_0·(1 − e^(−z/Z_0))], larger of the two states, N_h = P_h·D/2",
            "F_b = G_t for h/D ≤ 2, otherwise P_v(h)·π/4·D², G_t = W·g·h·π/4·D²",
        ),
        assumptions=(
            "The outlet lies in the middle, the material flows by gravity alone, and the walls are vertical.",
            "Density, friction and pressure ratio are the same at every depth.",
        ),
        limitations=(
            "Follows IS 9178 Part 1 of 1979. Newer codes, such as EN 1991-4, ask for higher discharge pressures and patch loads; see mechanical/L-1304.",
            "The outlet outside the middle, blowing in air, and mixing with air give higher loads. IS 9178 has extra rules for them that are not included.",
            "Close to the bottom IS 9178 lets the emptying pressure fall again. This is not used, on the safe side.",
            "The sum for the wall friction is printed in the standard with a misplaced bracket. The integral of the friction stress is used here.",
            "The friction angle changes with moisture and storage time. Have the material tested.",
        ),
        sources=(IS9178,),
        related=("mechanical/L-1304",),
        formula=_formula,
    )
)
