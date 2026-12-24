"""mechanical/K-7204 — crane rail on an elastic bed."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import STATICS, positive

CALC_ID = "mechanical/K-7204"


def _formula(v, ctx):
    stiff = v["elastic_modulus"] * v["rail_inertia"] * 1e7  # N·mm²
    bed = v["bed_stiffness"]  # N/mm²
    wave = (bed / (4.0 * stiff)) ** 0.25  # 1/mm
    loads = [(w["load"] * 1000.0, w["place"] * 1000.0) for w in v["wheels"]]

    def at(x):
        sink = moment = 0.0
        for force, place in loads:
            s = wave * abs(x - place)
            fade = math.exp(-s)
            sink += force * wave / (2.0 * bed) * fade * (math.cos(s) + math.sin(s))
            moment += force / (4.0 * wave) * fade * (math.cos(s) - math.sin(s))
        return sink, moment

    first, last = min(p for _, p in loads), max(p for _, p in loads)
    edge = math.pi / wave
    grid = [first - edge + (last - first + 2.0 * edge) * k / 4000 for k in range(4001)] + [p for _, p in loads]
    rows = [at(x) for x in grid]
    sink = max(r[0] for r in rows)
    high, low = max(r[1] for r in rows), min(r[1] for r in rows)
    result = {
        "bed_length": 1.0 / wave,
        "largest_sink": sink,
        "line_pressure": bed * sink,
        "largest_moment": high / 1e6,
        "smallest_moment": low / 1e6,
        "rail_stress": max(high, -low) / (v["rail_modulus"] * 1000.0),
    }
    if v["foot_width"] is not None:
        result["bed_pressure"] = bed * sink / v["foot_width"]
    if v["sleeper_spacing"] is not None:
        result["sleeper_load"] = bed * sink * v["sleeper_spacing"] / 1000.0
        if v["sleeper_spacing"] * wave > math.pi / 4.0:
            ctx.warn(
                "sleepers_too_far",
                "The sleepers are too far apart for an even bed. Take the rail as a beam on single supports.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Crane rail on the ground: stress and bed pressure",
        version="1.0.0",
        summary="Bending stress in a crane rail that lies on concrete, sleepers or ballast, its sinking, and the pressure or sleeper load below it, for several wheels close together.",
        keywords=(
            "crane rail elastic foundation",
            "gantry crane rail bending stress sleeper",
            "winkler beam rail wheel loads",
            "起重机 轨道 弹性地基 弯曲应力",
            "地面轨道 轨枕 压力",
            "龙门吊 钢轨 地基梁",
        ),
        inputs=(
            Param(
                "wheels",
                "Wheels on one rail.",
                kind="table",
                min_rows=1,
                max_rows=30,
                fields=(
                    positive("load", "Wheel load with its factor.", "kN", "P_i"),
                    Param("place", "Its place along the rail.", unit="m", symbol="x_i"),
                ),
            ),
            positive("rail_inertia", "Second moment of area of the rail, or of rail and beam.", "cm**4", "I"),
            positive("rail_modulus", "Its smaller section modulus.", "cm**3", "W"),
            positive("elastic_modulus", "Elastic modulus.", "GPa", "E"),
            positive(
                "bed_stiffness",
                "Load per length that makes the rail sink by one unit. For ground: stiffness per area times width.",
                "MPa",
                "k",
            ),
            positive("foot_width", "Width that presses on the bed.", "mm", "b", required=False),
            positive("sleeper_spacing", "Distance of the sleepers.", "mm", "t", required=False),
        ),
        outputs=(
            Output("bed_length", "Length that shows how far a wheel is felt.", "mm", "L_e"),
            Output("largest_sink", "Largest sinking of the rail.", "mm", "w"),
            Output("line_pressure", "Largest load per length on the bed.", "N/mm", "p_l"),
            Output("largest_moment", "Largest moment, tension at the foot.", "kN*m", "M_1"),
            Output("smallest_moment", "Largest moment the other way, tension at the head.", "kN*m", "M_2"),
            Output("rail_stress", "Largest bending stress in the rail.", "MPa", "σ"),
            Output("bed_pressure", "Largest pressure on the bed.", "MPa", "p"),
            Output("sleeper_load", "Largest load of one sleeper.", "kN", "S"),
        ),
        formulas=(
            "L_e = (4·E·I/k)^(1/4), s_i = |x − x_i|/L_e",
            "w(x) = Σ P_i/(2·k·L_e)·e^(−s_i)·(cos s_i + sin s_i)",
            "M(x) = Σ P_i·L_e/4·e^(−s_i)·(cos s_i − sin s_i)",
            "p_l = k·w, p = k·w/b, S = k·w·t",
            "σ = max(M_1, |M_2|)/W",
        ),
        assumptions=(
            "The rail is long and lies on an even bed that presses back in proportion to the sinking, up and down.",
            "Largest values are searched at each wheel and at 4001 places around them.",
        ),
        limitations=(
            "At a rail end or an open joint the moment and the pressure are larger, up to several times.",
            "Side forces and the local stress below the wheel in the rail head are left out.",
            "The bed stiffness is uncertain. Try a low and a high value.",
        ),
        sources=(STATICS,),
        related=("mechanical/G-3610", "mechanical/K-3305", "mechanical/K-3411", "mechanical/K-6109"),
        formula=_formula,
    )
)
