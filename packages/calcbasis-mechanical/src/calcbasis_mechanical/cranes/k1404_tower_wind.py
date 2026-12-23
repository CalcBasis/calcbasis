"""mechanical/K-1404 — wind force on a square lattice crane tower (ISO 4302)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import AIR, OLD_ISO, iso4302, positive, shielding

CALC_ID = "mechanical/K-1404"


def _formula(v, ctx):
    speed, width, height, solidity = v["wind_speed"], v["width"], v["height"], v["solidity"]
    pressure = AIR * speed**2
    shield = shielding(1.0, solidity)
    result = {"wind_pressure": pressure, "shielding_factor": shield}
    if v["members"] == "round":
        if v["tube_diameter"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a tower of tubes needs tube_diameter.",
                hint="The drag depends on the diameter times the wind speed.",
            )
        flow = v["tube_diameter"] * speed
        result["flow_number"] = flow
        factor = 1.4 if flow >= 6.0 else 1.2 * (1.0 + shield)
    else:
        factor = 1.7 * (1.0 + shield)
    line = solidity * width * pressure * factor / 1000.0
    face = line * height
    result.update(
        {
            "force_coefficient": factor,
            "solid_area": solidity * width * height,
            "line_load": line,
            "face_force": face,
            "corner_force": 1.2 * face,
            "face_moment": face * height / 2.0,
            "corner_moment": 1.2 * face * height / 2.0,
        }
    )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Wind force on a square lattice crane tower",
        version="1.0.0",
        summary="Wind force and base moment of a square lattice tower, with the wind on a face and on a corner, by ISO 4302.",
        keywords=(
            "tower crane mast wind load",
            "lattice tower force coefficient",
            "wind on corner of tower",
            "crane tower wind moment",
            "ISO 4302 lattice tower",
            "塔身风荷载",
            "格构塔架风力",
            "塔式起重机风力",
        ),
        inputs=(
            positive("width", "Width of a face of the tower.", "m", "b"),
            positive("height", "Height of the part in this wind.", "m", "H"),
            positive("solidity", "Solid area over enclosed area of one face.", None, "φ", hard_max=1.0),
            positive("wind_speed", "Design wind speed.", "m/s", "v_s", hard_max=100.0),
            Param(
                "members",
                "Flat-sided sections, such as angles and square tubes, or round tubes.",
                kind="choice",
                choices=("flat", "round"),
                default="flat",
                default_reason="angles or square tubes",
            ),
            positive("tube_diameter", "Diameter of the round tubes.", "m", "D", required=False),
        ),
        outputs=(
            Output("corner_force", "Force with the wind on a corner, the largest one.", "kN", "F_c"),
            Output("face_force", "Force with the wind on a face.", "kN", "F_f"),
            Output("corner_moment", "Moment at the foot, wind on a corner.", "kN*m", "M_c"),
            Output("face_moment", "Moment at the foot, wind on a face.", "kN*m", "M_f"),
            Output("line_load", "Force on one metre of height, wind on a face.", "kN/m", "w"),
            Output("force_coefficient", "Force coefficient on the solid area of one face.", "1", "C_f"),
            Output("shielding_factor", "Shielding factor for the rear face.", "1", "η"),
            Output("solid_area", "Solid area of one face.", "m**2", "A"),
            Output("wind_pressure", "Wind pressure.", "Pa", "p"),
            Output("flow_number", "Diameter times wind speed; the drag changes at 6 m²/s.", "m**2/s", "D·v_s"),
        ),
        formulas=(
            "p = 0.613·v_s², A = φ·b·H",
            "C_f = 1.7·(1 + η) for flat members; for tubes 1.2·(1 + η) below D·v_s = 6 m²/s and 1.4 from there on",
            "F_f = A·p·C_f, w = F_f/H, F_c = 1.2·F_f",
            "M_f = F_f·H/2, M_c = F_c·H/2",
        ),
        assumptions=(
            "The wind pressure is the same over the height. For wind out of service, run each 10 m on its own.",
            "All four faces are equal. η is taken from ISO 4302 table 3 at a spacing ratio of 1.",
        ),
        limitations=(
            OLD_ISO,
            "Ladders, cables, signs and the climbing frame catch extra wind.",
            "The moment counts from the foot of this part. Add the force of the jib and the parts above it.",
        ),
        sources=(
            iso4302("clauses 4 and 5.3, table 3", "Force coefficients of square towers and the factor for a corner."),
        ),
        related=("mechanical/K-1402", "mechanical/K-1401", "mechanical/K-7002", "mechanical/L-3211"),
        formula=_formula,
    )
)
