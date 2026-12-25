"""mechanical/K-6301 — guyed derrick with a boom."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-6301"


def _guys(count: int, first: float, pull: float) -> list[float]:
    """Guy forces for a horizontal pull at the top in line with guy 1; loose guys carry nothing."""
    lines = [math.cos(2.0 * math.pi * i / count) for i in range(count)]

    def forces(move: float) -> list[float]:
        return [max(0.0, first + move * c) for c in lines]

    def held(move: float) -> float:
        return sum(s * c for s, c in zip(forces(move), lines, strict=True))

    low, high = 0.0, first + pull + 1.0
    while held(high) < pull:
        high *= 2.0
    for _ in range(200):
        middle = (low + high) / 2.0
        if held(middle) < pull:
            low = middle
        else:
            high = middle
    return forces(high)


def _formula(v, ctx):
    height, boom = v["mast_height"], v["boom_length"]
    angle, slope = math.radians(v["boom_angle"]), math.radians(v["guy_angle"])
    radius, tip = boom * math.cos(angle), boom * math.sin(angle)
    if radius < 1e-6 * boom:
        raise CalcError(
            "out_of_scope", f"{CALC_ID}: the boom stands upright.", hint="Use a boom angle below 90 degrees."
        )
    weight = v["dynamic_factor"] * v["load_mass"] * GRAVITY + v["boom_mass"] * GRAVITY / 2.0
    across = weight * radius / height
    pull = across + v["wind_force"]
    count = round(v["guy_count"])
    first = v["guy_pretension"]
    guys = _guys(count, first * math.cos(slope), pull)
    guys = [value / math.cos(slope) for value in guys]
    loose = sum(1 for value in guys if value <= 1e-9 * max(guys)) if pull > 0.0 else 0
    if loose and first > 0.0:
        ctx.warn("guys_loose", "Guys on the side of the load go slack. A higher pretension keeps the mast steadier.")
    from_rope = weight * (height - tip) / height
    mast = sum(guys) * math.sin(slope) + from_rope + v["mast_mass"] * GRAVITY
    return {
        "guy_force": max(guys),
        "smallest_guy_force": min(guys),
        "loose_guys": float(loose),
        "mast_compression": mast,
        "boom_compression": weight * boom / height,
        "luffing_force": weight * math.hypot(radius, height - tip) / height,
        "top_pull": pull,
        "radius": radius,
        "foot_push": across,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Guyed derrick: guy pull, mast and boom forces",
        version="1.0.0",
        summary="Pull in the guys and compression in the mast and the boom of a guyed derrick, with pretension and with guys that go slack.",
        keywords=(
            "guyed derrick guy force",
            "guy derrick mast compression",
            "guy rope tension mast crane",
            "derrick boom luffing rope force",
            "缆风绳 拉力",
            "桅杆起重机 主桅 轴力",
            "缆风绳 桅杆 起重臂",
        ),
        inputs=(
            positive("mast_height", "From the foot of the mast to the guys and the luffing rope at its top.", "m", "H"),
            positive("boom_length", "From the foot of the mast to the boom head.", "m", "L"),
            Param(
                "boom_angle",
                "Angle of the boom above the horizontal.",
                unit="deg",
                symbol="θ",
                hard_min=0.0,
                hard_max=90.0,
            ),
            positive("load_mass", "Mass of the load with hook block and lifting gear.", "t", "m_Q"),
            Param(
                "dynamic_factor",
                "Factor on the load for hoisting.",
                unit="1",
                symbol="φ",
                default=1.0,
                default_reason="load at rest",
                hard_min=1.0,
                hard_max=3.0,
            ),
            optional_zero("boom_mass", "Mass of the boom.", "t", "m_b", "not counted"),
            optional_zero("mast_mass", "Mass of the mast.", "t", "m_m", "not counted"),
            Param(
                "guy_count",
                "Number of guys, spread evenly around the mast.",
                unit="1",
                symbol="n",
                hard_min=3,
                hard_max=12,
                whole=True,
            ),
            Param(
                "guy_angle",
                "Angle of the guys above the horizontal.",
                unit="deg",
                symbol="β",
                hard_min=5.0,
                hard_max=75.0,
            ),
            optional_zero("guy_pretension", "Pull in every guy without load.", "kN", "S_0", "guys only just straight"),
            optional_zero("wind_force", "Wind force at the top, toward the load.", "kN", "W", "no wind"),
        ),
        outputs=(
            Output("guy_force", "Largest pull in a guy.", "kN", "S_max"),
            Output("smallest_guy_force", "Smallest pull in a guy.", "kN", "S_min"),
            Output("loose_guys", "Number of slack guys.", "1", "n_0"),
            Output("mast_compression", "Compression at the foot of the mast.", "kN", "N_m"),
            Output("boom_compression", "Compression of the boom.", "kN", "N_b"),
            Output("luffing_force", "Pull in all parts of the luffing rope together.", "kN", "Z"),
            Output("top_pull", "Horizontal pull that the guys hold.", "kN", "H_t"),
            Output("radius", "Radius of the load.", "m", "R"),
            Output("foot_push", "Horizontal push of the boom at the foot.", "kN", "H_f"),
        ),
        formulas=(
            "P = φ·m_Q·g + m_b·g/2, R = L·cos θ",
            "H_f = P·R/H, H_t = H_f + W",
            "N_b = P·L/H, Z = P·√(R² + (H − L·sin θ)²)/H",
            "S_i = max(0, S_0 + u·cos(2π·i/n)), Σ S_i·cos β·cos(2π·i/n) = H_t gives u",
            "N_m = Σ S_i·sin β + P·(H − L·sin θ)/H + m_m·g",
        ),
        assumptions=(
            "The load hangs exactly opposite one guy, which gives this guy the largest pull.",
            "All guys are equal, straight and elastic. They can pull but not push.",
            "The boom turns about the foot of the mast, and the luffing rope runs from the top of the mast to the boom head.",
        ),
        limitations=(
            "The hoist rope along boom and mast adds compression and is not included.",
            "The sag of long guys makes them softer. Then the pull spreads in another way.",
            "Buckling of mast and boom, the safety factor of the ropes and the anchors are separate checks.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-4001", "mechanical/K-4015", "mechanical/K-6306"),
        formula=_formula,
    )
)
