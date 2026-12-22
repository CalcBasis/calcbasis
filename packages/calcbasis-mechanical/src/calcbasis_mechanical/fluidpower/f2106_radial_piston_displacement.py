"""mechanical/F-2106 — displacement of radial piston pumps and motors."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import DISPLACEMENT_HINT, efficiency, exactly_one
from ._geometry import SPEED_OPTIONAL, delivered
from ._oil import positive

CALC_ID = "mechanical/F-2106"

RADIAL = Source(
    title="CalcBasis derivation: swept volume of radial pistons",
    license_status="own_derivation",
    note="Each piston sweeps its area times its stroke on every stroke; with an eccentric the stroke is twice the "
    "eccentricity.",
)


def _formula(v, ctx):
    given = exactly_one(
        CALC_ID, v, ("eccentricity", "stroke", "wanted_displacement"), "Size of the stroke, or the wanted displacement."
    )
    area = v["piston_count"] * v["row_count"] * v["strokes_per_turn"] * math.pi * v["piston_diameter"] ** 2 / 4.0
    if given == "wanted_displacement":
        stroke = 1000.0 * v["wanted_displacement"] / area
    else:
        stroke = v["stroke"] if given == "stroke" else 2.0 * v["eccentricity"]
    displacement = area * stroke / 1000.0
    return {
        "displacement": displacement,
        "piston_stroke": stroke,
        "eccentricity_needed": stroke / 2.0,
        "torque_per_bar": displacement / (20.0 * math.pi),
        **delivered(displacement, v),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Radial piston pump or motor displacement",
        version="1.0.0",
        summary=(
            "Displacement per revolution of radial piston pumps and motors with an eccentric or with a cam ring "
            "of several lobes, or the stroke a wanted displacement needs, with flow and torque per bar."
        ),
        keywords=(
            "radial piston pump",
            "radial piston motor",
            "cam lobe motor",
            "multi stroke motor",
            "eccentric pump displacement",
            "low speed high torque motor",
            "径向柱塞泵",
            "径向柱塞马达",
            "内曲线马达",
            "多作用马达",
            "偏心距",
        ),
        inputs=(
            Param("piston_count", "Pistons in one row.", symbol="z", hard_min=1.0, whole=True),
            positive("piston_diameter", "Diameter of a piston.", "mm", "d"),
            positive(
                "eccentricity",
                "Eccentricity of the shaft or ring; the stroke is twice as long.",
                "mm",
                "e",
                required=False,
            ),
            positive("stroke", "Stroke of a piston, for example the height of a cam lobe.", "mm", "h", required=False),
            positive(
                "wanted_displacement",
                f"Displacement wanted, to get the stroke. {DISPLACEMENT_HINT}",
                "cm**3/rev",
                "V_w",
                required=False,
            ),
            Param(
                "row_count",
                "Rows of pistons.",
                symbol="j",
                required=False,
                default=1,
                default_reason="one row",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "strokes_per_turn",
                "Working strokes of a piston in one turn: 1 for an eccentric, the number of lobes for a cam ring.",
                symbol="x",
                required=False,
                default=1,
                default_reason="eccentric",
                hard_min=1.0,
                whole=True,
            ),
            SPEED_OPTIONAL,
            efficiency(
                "volumetric_efficiency",
                "Volumetric efficiency of the pump.",
                "η_v",
                required=False,
                default=1.0,
                default_reason="theoretical flow without leakage",
            ),
        ),
        outputs=(
            Output("displacement", "Geometric displacement per revolution.", "cm**3/rev", "V_g"),
            Output("piston_stroke", "Stroke of a piston.", "mm", "h_K"),
            Output("eccentricity_needed", "Eccentricity that gives this stroke.", "mm", "e_K"),
            Output("torque_per_bar", "Torque of a motor per bar, without losses.", "N*m/bar", "T_b"),
            Output("flow", "Flow of a pump at the speed, with the volumetric efficiency.", "L/min", "Q"),
        ),
        formulas=(
            "h_K = 2·e or h",
            "V_g = x·j·z·π/4·d²·h_K",
            "h_K = 4·V_w/(π·d²·x·j·z), e_K = h_K/2",
            "T_b = V_g/(2·π)",
            "Q = V_g·n·η_v",
        ),
        assumptions=(("All pistons are equal and make the full stroke."),),
        limitations=(
            ("Contact stress between roller and cam ring limits the pressure of cam motors; it is not checked."),
        ),
        sources=(RADIAL,),
        related=(
            "mechanical/F-2104",
            "mechanical/F-2105",
            "mechanical/F-2001",
            "mechanical/F-2202",
        ),
        formula=_formula,
    )
)
