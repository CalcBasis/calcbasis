"""mechanical/K-8104 — festoon cable loops and their rail on a crane."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-8104"


def _catenary(length, width):
    """Parameter c of the chain line with this length between two level points."""
    ratio = length / width
    low, high = 1e-9, 1.0
    while math.sinh(high) / high < ratio:
        high *= 2.0
    for _ in range(200):
        mid = 0.5 * (low + high)
        if math.sinh(mid) / mid < ratio:
            low = mid
        else:
            high = mid
    return width / (2.0 * high), high


def _crowd_moment(force, pitch, count, span):
    """Largest moment of a span with a row of equal forces that can stand anywhere."""
    best = 0.0
    for m in range(1, count + 1):
        if (m - 1) * pitch > span:
            break
        gap = 0.0 if m % 2 else pitch / 2.0
        shift = min(gap / 2.0, (span - (m - 1) * pitch) / 2.0)
        left = (m - 1) // 2
        held = m * force * (span / 2.0 - shift) / span * (span / 2.0 + shift - gap)
        best = max(best, held - force * pitch * left * (left + 1) / 2.0)
    return best


def _formula(v, ctx):
    loops, parked, span = round(v["loops"]), v["parked_pitch"] / 1000.0, v["hanger_distance"]
    open_ = parked + v["travel"] / loops
    length = open_ * (1.0 + v["spare"] / 100.0)
    weight = v["cable_mass"] / 1000.0 * GRAVITY  # kN/m
    wide, wide_turn = _catenary(length, open_)
    tight, tight_turn = _catenary(length, parked)
    sag = wide * (math.cosh(wide_turn) - 1.0)
    force = weight * length + v["trolley_mass"] / 1000.0 * GRAVITY
    rail = v["rail_mass"] / 1000.0 * GRAVITY
    distances = sorted(abs(i) * parked for i in range(-(loops + 1), loops + 2))[: loops + 1]
    hanger = sum(force * max(1.0 - x / span, 0.0) for x in distances) + rail * span
    out = {
        "loop_length": length,
        "cable_length": length * loops,
        "parked_depth": tight * (math.cosh(tight_turn) - 1.0) * 1000.0,
        "open_sag": sag * 1000.0,
        "open_pitch": open_,
        "pull": weight * wide,
        "cable_force": weight * (wide + sag),
        "trolley_load": force,
        "parked_length": parked * loops,
        "rail_moment": _crowd_moment(force, parked, loops + 1, span) + rail * span**2 / 8.0,
        "hanger_load": hanger,
    }
    if v["rail_modulus"] is not None:
        out["rail_stress"] = out["rail_moment"] / v["rail_modulus"] * 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Festoon cables on a crane: loops and rail",
        version="1.0.0",
        summary="Cable length, depth of the loops, pull of the stretched cable, load on each cable trolley, and bending of the rail with all trolleys parked close together.",
        keywords=(
            "festoon system cable length crane",
            "festoon loop depth",
            "cable trolley C rail load",
            "how many cable loops for crane travel",
            "电缆 滑车 悬挂 长度",
            "电缆 滑架 C 型 轨 受力",
            "行车 电缆 小车 弧垂",
            "起重机 移动 供电 电缆 挂数",
        ),
        inputs=(
            positive("travel", "Travel of the trolley or crane.", "m", "s"),
            Param(
                "loops",
                "Number of cable loops.",
                unit="1",
                symbol="n",
                required=True,
                whole=True,
                hard_min=1,
                hard_max=100,
            ),
            positive("spare", "Extra cable length over the stretched distance.", "percent", "k"),
            positive("parked_pitch", "Distance of the cable trolleys when they are parked.", "mm", "w"),
            positive("cable_mass", "Mass of all cables for each metre.", "kg/m", "m_c"),
            positive("trolley_mass", "Mass of one cable trolley with clamp.", "kg", "m_t"),
            positive("hanger_distance", "Distance of the hangers of the rail.", "m", "a"),
            optional_zero("rail_mass", "Mass of the rail for each metre.", "kg/m", "m_r", "own weight left out"),
            positive("rail_modulus", "Section modulus of the rail.", "cm**3", "W", required=False),
        ),
        outputs=(
            Output("cable_length", "Cable length in all loops.", "m", "L"),
            Output("loop_length", "Cable length of one loop.", "m", "L_1"),
            Output("parked_depth", "Depth of the loops when parked.", "mm", "h"),
            Output("open_sag", "Sag of the loops when stretched.", "mm", "f"),
            Output("open_pitch", "Distance of the cable trolleys when stretched.", "m", "d"),
            Output("pull", "Level pull of the stretched cable.", "kN", "H"),
            Output("cable_force", "Largest force in the cable.", "kN", "S"),
            Output("trolley_load", "Load on one cable trolley.", "kN", "F"),
            Output("parked_length", "Length of the parked row.", "m", "L_p"),
            Output("rail_moment", "Largest bending moment of the rail.", "kN*m", "M"),
            Output("rail_stress", "Bending stress of the rail.", "MPa", "σ"),
            Output("hanger_load", "Largest load on one hanger.", "kN", "R"),
        ),
        formulas=(
            "d = w + s/n, L_1 = d·(1 + k), L = n·L_1, L_p = n·w",
            "L_1 = 2·c·sinh(d/(2·c)), f = c·[cosh(d/(2·c)) − 1]",
            "H = m_c·g·c, S = m_c·g·(c + f)",
            "L_1 = 2·c_p·sinh(w/(2·c_p)), h = c_p·[cosh(w/(2·c_p)) − 1]",
            "F = (m_c·L_1 + m_t)·g",
            "M = max M_x(F, F, …) + m_r·g·a²/8, σ = M/W",
            "R = Σ F·(1 − x_i/a) + m_r·g·a, x_i < a",
        ),
        assumptions=(
            "The cables hang freely like a chain and have no bending stiffness.",
            "Every trolley carries one full loop.",
            "The rail rests freely on its hangers. The parked trolleys can stand anywhere on it.",
        ),
        limitations=(
            "Stiff cables hang less deep and need a smallest bending radius. The maker of the cable gives it.",
            "Fast travel swings the loops and pulls harder. Towing ropes or chains between the trolleys take that force.",
            "Add the cable from the last trolley to the terminal boxes.",
            "Keep the depth of the loops clear of parts that move below.",
        ),
        sources=(STATICS,),
        related=(
            "mechanical/K-8101",
            "mechanical/K-1111",
            "mechanical/K-3412",
        ),
        formula=_formula,
    )
)
