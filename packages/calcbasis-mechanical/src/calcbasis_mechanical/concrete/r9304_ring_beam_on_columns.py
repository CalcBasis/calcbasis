"""mechanical/R-9304 — Ring beam on columns (JGJ 22)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._beam import (
    statics,
)
from ._shell import SCOPE_SHELL, jgj22

CALC_ID = "mechanical/R-9304"


def _formula(v, ctx):
    count = v["columns"]
    half = math.pi / count
    load, radius = v["load"], v["radius"]
    unit = load * radius**2
    turn = math.acos(math.sin(half) / half)
    result = {
        "span_moment": unit * (half / math.sin(half) - 1.0),
        "support_moment": unit * (half / math.tan(half) - 1.0),
        "largest_torsion": unit * abs(half * math.sin(turn) / math.sin(half) - turn),
        "torsion_angle": math.degrees(turn),
        "shear": load * radius * half,
        "column_load": 2.0 * load * radius * half,
        "column_distance": 2.0 * radius * math.sin(half),
        "axial_force": v["push"] * radius,
    }
    if v["angle"] is not None:
        place = math.radians(v["angle"])
        if place > half * (1.0 + 1e-9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: angle goes from 0 at mid-span to {math.degrees(half):.4g}° at the column.",
                hint="Measure it from the middle of the span.",
            )
        result["moment_at_angle"] = unit * (half * math.cos(place) / math.sin(half) - 1.0)
        result["torsion_at_angle"] = unit * (half * math.sin(place) / math.sin(half) - place)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Ring beam on columns (JGJ 22)",
        version="1.0.0",
        summary="Bending moments, shear force and twisting moment of a ring beam that stands on evenly spaced columns under an even line load, and its tension from the push of a dome, to JGJ 22.",
        keywords=(
            "ring beam",
            "circular beam",
            "curved beam",
            "torsion",
            "columns in a circle",
            "dome",
            "环梁",
            "圆形曲梁",
            "支柱",
            "扭矩",
            "薄壳外环",
            "水塔环梁",
            "JGJ 22",
        ),
        inputs=(
            positive("load", "Even line load on the ring beam with its own weight.", "kN/m", "p_L"),
            positive("radius", "Radius of the axis of the ring beam.", "m", "r_a"),
            Param("columns", "Number of columns, evenly spaced.", whole=True, unit="1", symbol="n", hard_min=3),
            zero("push", "Horizontal push of the dome on the ring, outward.", "kN/m", "n_h", "no push from a dome"),
            Param(
                "angle",
                "Angle from the middle of a span, for the moments at one place.",
                unit="deg",
                symbol="θ_x",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("span_moment", "Moment in the middle of a span, tension at the bottom.", "kN*m", "M_bc"),
            Output("support_moment", "Moment at the columns, below zero for tension at the top.", "kN*m", "M_bs"),
            Output("largest_torsion", "Largest twisting moment.", "kN*m", "T_max"),
            Output("torsion_angle", "Angle of this place from the middle of the span.", "deg", "θ_m"),
            Output("shear", "Shear force beside a column.", "kN", "V"),
            Output("column_load", "Load on each column.", "kN", "R"),
            Output("column_distance", "Straight distance between two columns.", "m", "l"),
            Output("axial_force", "Tension in the ring from the push.", "kN", "N_ba"),
            Output("moment_at_angle", "Moment at the given angle.", "kN*m", "M_bx"),
            Output("torsion_at_angle", "Twisting moment at the given angle.", "kN*m", "T_bx"),
        ),
        formulas=(
            "M_bc = p_L·r_a²·(θ_c/sin(θ_c) − 1), θ_c = π/n",
            "M_bs = p_L·r_a²·(θ_c/tan(θ_c) − 1)",
            "M_bx = p_L·r_a²·(θ_c·cos(θ_x)/sin(θ_c) − 1), T_bx = p_L·r_a²·(θ_c·sin(θ_x)/sin(θ_c) − θ_x)",
            "T_max at cos(θ_m) = sin(θ_c)/θ_c",
            "V = p_L·r_a·π/n, R = 2·V, N_ba = n_h·r_a",
        ),
        assumptions=(
            "The columns are the same and do not sink. The beam rests on them without a moment along its axis.",
            "The load acts on the axis of the beam.",
        ),
        limitations=(
            SCOPE_SHELL,
            "The moment that a shell puts on its ring (R-9301) adds to these moments.",
            "Uneven snow and wind load the columns differently (5.5.4).",
            "At the columns the twisting moment is zero. The largest one does not meet the largest bending moment.",
            "Check the beam under bending, shear, twist and tension (R-2205).",
        ),
        sources=(
            jgj22("5.5.1 and 5.5.3", "Ring beam on columns."),
            statics,
        ),
        related=(
            "mechanical/R-9301",
            "mechanical/R-9303",
            "mechanical/R-2205",
        ),
        formula=_formula,
    )
)
