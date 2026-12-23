"""mechanical/C-6205 — Driven pile capacity from SPT, Brown method (FHWA GEC 12)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gec12, not_negative, positive
from ._piles import FACTOR, FS, LOAD, usable

CALC_ID = "mechanical/C-6205"

_KSF = 47.88025898  # kPa
# Ground: shaft constants A_b in ksf and B_b in ksf per blow, Table 7-10.
_COMPRESSION = {1: (0.555, 0.040), 2: (0.888, 0.0), 3: (2.89, 0.0)}
_TENSION = {1: (0.522, 0.0376), 2: (0.835, 0.0), 3: (2.71, 0.0)}
SCOPE = "Follows a manual of the FHWA. The AASHTO specifications decide for a bridge in the United States."


def _formula(v, ctx):
    kind, size = v["pile_type"], v["pile_size"]
    height, steel, wall = v["section_height"], v["steel_area"], v["wall_thickness"]
    if (kind == "h_pile") != (height is not None and steel is not None):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: an H-pile, and only an H-pile, needs section_height and steel_area.",
            hint="Take them from the table of the section.",
        )
    if (kind == "open_pipe") != (wall is not None):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: an open pipe, and only an open pipe, needs wall_thickness.",
            hint="A pipe with a closed toe counts as pile_type round.",
        )
    if kind == "h_pile":
        perimeter, box = 2.0 * (size + height), size * height
        solid, share = steel / 1e4, 0.67
        if solid >= box:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the steel area is larger than the box around the section.",
                hint="steel_area is in cm² unless you give another unit.",
            )
    elif kind == "square":
        perimeter, box, solid, share = 4.0 * size, size**2, size**2, 0.0
    else:
        perimeter, box, share = math.pi * size, math.pi * size**2 / 4.0, 0.42
        solid = box
        if kind == "open_pipe":
            if 2.0 * wall / 1000.0 >= size:
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: the walls fill the pipe.",
                    hint="wall_thickness is in mm, pile_size in m, unless you give other units.",
                )
            solid = box - math.pi * (size - 2.0 * wall / 1000.0) ** 2 / 4.0
    pulled, vibrated = v["loading"] == "tension", v["driving"] == "vibratory"
    table, driving = (_TENSION if pulled else _COMPRESSION), (0.68 if vibrated else 1.0)
    shaft = 0.0
    for r in v["layers"]:
        a, b = table[int(r["ground"])]
        shaft += perimeter * r["thickness"] * driving * (a + b * min(max(r["blow_count"], 3.0), 50.0)) * _KSF
    result = {"shaft_resistance": shaft}
    toe = 0.0
    if not pulled:
        if v["toe_blow_count"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a pile in compression needs toe_blow_count.",
                hint="Mean N60 at the toe of the pile.",
            )
        unit = 3.55 * min(max(v["toe_blow_count"], 3.0), 50.0) * _KSF * (0.56 if vibrated else 1.0)
        toe = unit * (solid + (box - solid) * share)
        result |= {"toe_resistance": toe, "unit_toe": unit, "plug_area": 1e4 * (box - solid)}
    if any(not 3.0 <= r["blow_count"] <= 50.0 for r in v["layers"]):
        ctx.warn("blow_count_limited", "Blow counts below 3 count as 3 and above 50 as 50.")
    total = shaft + toe
    return {
        "nominal_resistance": total,
        **usable(v, total, ctx, CALC_ID),
        **result,
        "length": sum(r["thickness"] for r in v["layers"]),
        "perimeter": perimeter,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Driven pile capacity from SPT, Brown method (FHWA GEC 12)",
        version="1.0.0",
        summary="First estimate of the shaft and toe resistance of a driven pile in any soil from the standard penetration test, by the method of Brown as given in FHWA GEC 12.",
        keywords=(
            "driven pile capacity from SPT blow counts",
            "how much a driven pile can carry",
            "标贯击数估算打入桩承载力",
            "Brown method",
            "SPT pile capacity",
            "driven pile",
            "N60",
            "open pipe pile",
            "H-pile capacity",
            "vibratory driving",
            "标准贯入法",
            "打入桩承载力",
            "标贯击数",
            "H 型钢桩",
            "开口管桩",
            "美国桩基",
        ),
        inputs=(
            Param(
                "pile_type",
                "Kind of pile. A pipe with a closed toe is round.",
                kind="choice",
                choices=("round", "square", "open_pipe", "h_pile"),
            ),
            positive("pile_size", "Outer diameter, side of a square, or flange width of an H-pile.", "m", "b"),
            positive("section_height", "H-pile: height of the section.", "m", "h", False),
            positive("steel_area", "H-pile: area of the steel.", "cm**2", "A_st", False),
            positive("wall_thickness", "Open pipe: wall thickness.", "mm", "t", False),
            Param(
                "loading",
                "Direction of the load.",
                kind="choice",
                choices=("compression", "tension"),
                default="compression",
                default_reason="the usual case",
            ),
            Param(
                "driving",
                "How the pile goes in: impact hammer, or vibrated for a part of the way.",
                kind="choice",
                choices=("impact", "vibratory"),
                default="impact",
                default_reason="the method was fitted mostly to impact driven piles",
            ),
            Param(
                "layers",
                "Soil layers from the ground down to the toe.",
                kind="table",
                min_rows=1,
                max_rows=40,
                fields=(
                    positive("thickness", "Length of the pile in this layer.", "m", "l_i"),
                    not_negative("blow_count", "Mean blow count for 60 % energy.", "1", "N_i"),
                    Param(
                        "ground",
                        "Ground: 1 clay to sand, 2 gravelly sand to boulders, 3 rock.",
                        symbol="g_i",
                        whole=True,
                        hard_min=1.0,
                        hard_max=3.0,
                    ),
                ),
            ),
            not_negative(
                "toe_blow_count", "Blow count for 60 % energy at the toe. Not used for tension.", "1", "N_t", False
            ),
            FACTOR,
            FS,
            LOAD,
        ),
        outputs=(
            Output("nominal_resistance", "Nominal resistance of the pile.", "kN", "R_n"),
            Output(
                "usable_resistance",
                "Resistance that may be used, with the resistance factor or the safety factor.",
                "kN",
                "R_a",
            ),
            Output("utilization", "Load over the usable resistance.", "percent", "η"),
            Output("shaft_resistance", "Shaft resistance.", "kN", "R_s"),
            Output("toe_resistance", "Toe resistance.", "kN", "R_p"),
            Output("unit_toe", "Unit toe resistance.", "kPa", "q_p"),
            Output("plug_area", "Area of the soil plug at the toe.", "cm**2", "A_pp"),
            Output("length", "Length of the pile in the ground.", "m", "L"),
            Output("perimeter", "Perimeter that counts.", "m", "p"),
        ),
        formulas=(
            "R_n = R_s + R_p",
            "R_s = p·Σ F_vs·(A_b + B_b·N_i)·l_i",
            "R_p = q_p·(A_p + A_pp·F_p)",
            "q_p = 3.55 ksf·N_t, times 0.56 for vibrated piles",
            "3 ≤ N ≤ 50",
            "R_a = φ·R_n or R_n/F_S",
            "η = N/R_a",
        ),
        assumptions=(
            "F_vs is 1.0 for impact driving and 0.68 for vibratory driving; the second value is printed for tension and is used here for compression too.",
            "The plug counts with F_p of 0.42 in open pipes and 0.67 in H-piles. An H-pile has the perimeter of the box around it, a pipe only its outer face.",
            "In tension the toe gives nothing. The weight of the pile is not added.",
        ),
        limitations=(
            SCOPE,
            "Use it only for first estimates of the length, as GEC 12 says.",
            "Table 7-10 prints for gravel and rock in compression a B_b that repeats A_b. That gives impossible values, and the rows for tension have zero there, so zero is used.",
            "The method rests on 71 load tests in California.",
        ),
        sources=(gec12("7.2.1.3.5, equations 7-21 to 7-23, Table 7-10", "Formulas, limits and constants."),),
        related=(
            "mechanical/C-6202",
            "mechanical/C-6203",
            "mechanical/C-6211",
            "mechanical/C-6903",
        ),
        formula=_formula,
    )
)
