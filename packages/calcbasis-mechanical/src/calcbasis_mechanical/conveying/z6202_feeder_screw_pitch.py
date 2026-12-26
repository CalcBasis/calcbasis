"""mechanical/Z-6202 — screw feeder with growing pitch or shrinking shaft for an even draw."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import DRAW, scope_error

CALC_ID = "mechanical/Z-6202"


def _formula(v, ctx):
    size, shaft, length = v["screw_diameter"], v["shaft_diameter"], v["outlet_length"]
    first, last = v["first_pitch"], v["last_pitch"]
    if shaft >= size:
        raise CalcError("invalid_value", f"{CALC_ID}: the shaft is not thinner than the screw.", hint="Check both.")
    if last < first:
        raise scope_error(CALC_ID, "the pitch must not shrink towards the front.", "Swap first_pitch and last_pitch.")
    ring = size**2 - shaft**2
    flow = 6e-11 * v["filling"] * v["bulk_density"] * v["speed"] * last * math.pi * ring / 4.0
    grow = (last - first) / length
    out = {
        "mass_flow": flow,
        "rear_share": first / last,
        "draw": 1000.0 * flow * (last - first) / last / length,
        "turns": length / first if last == first else math.log1p((last - first) / first) / grow,
        "rear_shaft": math.sqrt(size**2 - ring * first / last),
    }
    if last == first:
        ctx.warn("rear_only", "With a constant pitch and shaft the screw takes in material at the rear end only.")
    else:
        out["even_length"] = first / grow
    if v["place"] is not None:
        if v["place"] > length * (1.0 + 1e-9):
            raise CalcError("invalid_value", f"{CALC_ID}: the place lies in front of the outlet.", hint="Check place.")
        here = first + grow * v["place"]
        out["place_pitch"] = here
        out["place_shaft"] = math.sqrt(size**2 - ring * here / last)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Screw feeder with growing pitch or shrinking shaft for an even draw",
        version="1.0.0",
        summary="Pitch along a screw feeder that takes in the same amount over the whole length of a bin outlet, or the shaft diameter for a constant pitch, the flow, the draw per metre and the number of turns.",
        keywords=(
            "screw feeder",
            "variable pitch",
            "tapered shaft",
            "even draw",
            "bin outlet",
            "螺旋给料机",
            "变螺距",
            "变轴径",
            "锥形轴",
            "均匀取料",
            "料仓出口",
        ),
        inputs=(
            Param(
                "screw_diameter", "Diameter of the screw.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "shaft_diameter",
                "Diameter of the shaft at the front end of the outlet.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
            ),
            Param(
                "outlet_length",
                "Length of the outlet above the screw.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "first_pitch", "Pitch at the rear end.", unit="mm", symbol="S_0", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "last_pitch", "Pitch at the front end.", unit="mm", symbol="S_L", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("speed", "Speed of the screw.", unit="rpm", symbol="n", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "filling",
                "Volumetric efficiency of the full screw.",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param("bulk_density", "Bulk density.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "place",
                "Distance from the rear end where pitch and shaft are wanted.",
                unit="mm",
                symbol="x",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("mass_flow", "Flow out of the feeder.", "t/h", "Q"),
            Output("rear_share", "Share of it that the first turn takes in at the rear wall.", "1", "k_0"),
            Output("draw", "Flow taken in per metre of the outlet in front of that.", "t/(h*m)", "q"),
            Output("turns", "Turns of the screw below the outlet.", "1", "N"),
            Output("place_pitch", "Pitch at the place.", "mm", "S_x"),
            Output("rear_shaft", "Shaft diameter at the rear for a constant pitch equal to the last one.", "mm", "d_0"),
            Output("place_shaft", "Shaft diameter at the place for this screw.", "mm", "d_x"),
            Output(
                "even_length", "Length over which the draw of the first turn would be as even as the rest.", "mm", "L_0"
            ),
        ),
        formulas=(
            "Q = 6·10⁻¹¹·η·ρ·n·S_L·π·(D² − d²)/4",
            "S_x = S_0 + (S_L − S_0)·x/L, k_0 = S_0/S_L",
            "q = 1000·Q·(1 − k_0)/L, L_0 = L·S_0/(S_L − S_0)",
            "N = L·ln(S_L/S_0)/(S_L − S_0)",
            "d_x = √(D² − (D² − d²)·S_x/S_L)",
        ),
        assumptions=(
            "The screw is full below the outlet, and its efficiency is the same everywhere.",
            "The pitch grows in a straight line. The first turn fills itself completely at the rear wall.",
        ),
        limitations=(
            "Very short pitches turn the material with the screw, and very long ones push it poorly. Makers state the range for their screws.",
            "Even draw also needs a hopper with mass flow: see mechanical/Z-4406 for its slope.",
        ),
        sources=(DRAW,),
        related=(
            "mechanical/Z-6001",
            "mechanical/Z-7106",
            "mechanical/Z-7201",
            "mechanical/Z-6009",
        ),
        formula=_formula,
    )
)
