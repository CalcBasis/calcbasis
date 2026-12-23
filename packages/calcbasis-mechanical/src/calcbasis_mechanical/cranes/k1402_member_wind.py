"""mechanical/K-1402 — wind force on crane members and frames with shielding (ISO 4302)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import AIR, OLD_ISO, interpolate, iso4302, positive, shielding

CALC_ID = "mechanical/K-1402"
SLENDERNESS = (5.0, 10.0, 20.0, 30.0, 40.0, 50.0)
FLAT = (1.3, 1.35, 1.6, 1.65, 1.7, 1.9)
ROUND_SLOW = (0.75, 0.80, 0.90, 0.95, 1.0, 1.1)
ROUND_FAST = (0.60, 0.65, 0.70, 0.70, 0.75, 0.8)
BOX_RATIO = (0.25, 0.5, 1.0, 2.0)
BOX = (
    (0.8, 0.9, 0.9, 1.0, 1.0),
    (1.0, 1.2, 1.3, 1.35, 1.4),
    (1.40, 1.55, 1.75, 1.85, 1.9),
    (1.55, 1.75, 1.95, 2.1, 2.2),
)
MEMBERS = ("flat_member", "round_member", "box_member")
ROUND = ("round_member", "round_frame")


def _need(v, name, what):
    if v[name] is None:
        raise CalcError("missing_input", f"{CALC_ID}: {what} needs {name}.", hint=f"Give {name}.")
    return v[name]


def _formula(v, ctx):
    shape, speed, breadth = v["shape"], v["wind_speed"], v["breadth"]
    pressure = AIR * speed**2
    result = {"wind_pressure": pressure}
    gross = breadth * v["length"]
    if shape in MEMBERS:
        slender = v["length"] / breadth
        result["slenderness"] = slender
        solidity = 1.0
    elif shape == "machinery_house":
        solidity = 1.0
    else:
        solidity = _need(v, "solidity", "a lattice frame")
    if shape in ROUND:
        diameter = breadth if shape == "round_member" else _need(v, "tube_diameter", "a frame of tubes")
        flow = diameter * speed
        result["flow_number"] = flow
        fast = flow >= 6.0
    if shape == "flat_member":
        factor = interpolate(slender, SLENDERNESS, FLAT)
    elif shape == "round_member":
        factor = interpolate(slender, SLENDERNESS, ROUND_FAST if fast else ROUND_SLOW)
    elif shape == "box_member":
        ratio = breadth / _need(v, "depth", "a box section")
        factor = interpolate(ratio, BOX_RATIO, [interpolate(slender, SLENDERNESS[:5], row) for row in BOX])
        if slender > 40.0:
            ctx.warn("slender_box", "ISO 4302 gives no value for boxes above a slenderness of 40; that value is used.")
    elif shape == "flat_frame":
        factor = 1.7
    elif shape == "round_frame":
        factor = 0.8 if fast else 1.2
    else:
        factor = 1.1
    area = gross * solidity
    first = area * pressure * factor * math.sin(math.radians(v["wind_angle"])) ** 2 / 1000.0
    number = int(v["frames"])
    total = 1.0
    if number > 1:
        ratio = _need(v, "spacing", "more than one frame") / breadth
        shield = shielding(ratio, solidity)
        result["shielding_factor"] = shield
        result["spacing_ratio"] = ratio
        if ratio < 0.5:
            ctx.warn(
                "close_frames", "The table of shielding factors starts at a spacing ratio of 0.5; that value is used."
            )
        for k in range(1, number):
            term = shield ** min(k, 8)
            total += term if k == 1 else max(term, 0.10)
    result.update(
        {
            "force_coefficient": factor,
            "area": area,
            "first_force": first,
            "total_force": first * total,
            "frame_sum": total,
        }
    )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Wind force on crane members, girders and lattice frames",
        version="1.0.0",
        summary="Force coefficient and wind force of a crane member, box girder, lattice frame or machinery house, and of several equal ones behind each other with shielding, by ISO 4302.",
        keywords=(
            "wind force crane girder",
            "force coefficient lattice boom",
            "shielding factor second girder",
            "aerodynamic slenderness",
            "ISO 4302",
            "起重机风力系数",
            "挡风折减系数",
            "桁架风力",
        ),
        inputs=(
            Param(
                "shape",
                "flat_member: rolled or hollow section, plate. round_member: tube. box_member: box above about 350 mm. flat_frame, round_frame: lattice of flat-sided or round members. machinery_house: clad box on the ground or a solid base.",
                kind="choice",
                choices=("flat_member", "round_member", "box_member", "flat_frame", "round_frame", "machinery_house"),
            ),
            positive("length", "Length of the member or frame.", "m", "l"),
            positive("breadth", "Breadth across the wind: section height, tube diameter or frame height.", "m", "b"),
            positive("wind_speed", "Design wind speed.", "m/s", "v_s", hard_max=100.0),
            positive("depth", "Depth of a box section along the wind.", "m", "d", required=False),
            positive(
                "solidity", "Solid area over enclosed area of a lattice frame.", None, "φ", required=False, hard_max=1.0
            ),
            positive("tube_diameter", "Diameter of the tubes in a round frame.", "m", "D", required=False),
            Param(
                "frames",
                "Equal members or frames behind each other.",
                symbol="n",
                default=1,
                default_reason="single member or frame",
                hard_min=1,
                hard_max=100,
                whole=True,
            ),
            positive("spacing", "Clear distance between facing sides.", "m", "a", required=False),
            Param(
                "wind_angle",
                "Angle between the wind and the length of the member.",
                unit="deg",
                symbol="θ",
                default=90.0,
                default_reason="wind square to the member",
                hard_min=0.0,
                hard_max=90.0,
            ),
        ),
        outputs=(
            Output("total_force", "Wind force on all members or frames.", "kN", "F"),
            Output("first_force", "Wind force on the first one.", "kN", "F_1"),
            Output("force_coefficient", "Force coefficient.", "1", "C_f"),
            Output("wind_pressure", "Wind pressure.", "Pa", "p"),
            Output("area", "Solid area of one member or frame.", "m**2", "A"),
            Output("shielding_factor", "Shielding factor for the second one.", "1", "η"),
            Output("frame_sum", "Total force over force on the first one.", "1", "k_n"),
            Output("slenderness", "Aerodynamic slenderness.", "1", "l/b"),
            Output("spacing_ratio", "Spacing ratio.", "1", "a/b"),
            Output("flow_number", "Diameter times wind speed; the drag drops at 6 m²/s.", "m**2/s", "D·v_s"),
        ),
        formulas=(
            "p = 0.613·v_s²",
            "A = b·l for members and houses, A = φ·b·l for lattice frames",
            "C_f from ISO 4302 table 2: members by l/b, boxes also by b/d, tubes also by D·v_s; frames 1.7, 1.2 or 0.8; houses 1.1",
            "F_1 = A·p·C_f·sin²θ",
            "k_n = 1 + η + η² + … up to n − 1, with η⁸ from the ninth frame on and at least 0.10 for each power from the third frame on; η from table 3 by a/b and φ",
            "F = k_n·F_1",
        ),
        assumptions=(
            "Values between the lines of the tables are interpolated. Outside the tables the end values are used.",
            "All frames are equal and equally spaced.",
        ),
        limitations=(
            OLD_ISO,
            "For plain girders behind each other the solidity is 1, which gives the values for 0.6 and more.",
            "A frame of mixed flat and round members needs one run for each kind with its own area.",
            "Parts of a rear girder that stick out behind the front one get the full wind. Add them as a separate run.",
        ),
        sources=(
            iso4302(
                "clauses 4, 5.1, 5.2 and 5.4, tables 2 and 3", "Force coefficients, shielding and wind at an angle."
            ),
        ),
        related=("mechanical/K-1401", "mechanical/K-1404", "mechanical/L-3211"),
        formula=_formula,
    )
)
