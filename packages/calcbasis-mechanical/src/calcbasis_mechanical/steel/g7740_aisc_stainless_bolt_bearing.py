"""mechanical/G-7740 — bearing and tearout at bolt holes in stainless steel, AISC 370-25 section J3.10."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7740"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    d, hole, thick, fu = v["bolt_diameter"], v["hole_diameter"], v["thickness"], v["tensile_strength"]
    if hole <= d:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the hole is not larger than the bolt. No result is returned.",
            hint="Check the two diameters.",
        )
    count, rows, pitch, gauge = v["bolts_in_line"], v["rows"], v["pitch"], v["gauge"]
    if count > 1 and pitch is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the spacing along the force is missing. No result is returned.",
            hint="Enter pitch, or set bolts_in_line to 1.",
        )
    if rows > 1 and gauge is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the spacing across the force is missing. No result is returned.",
            hint="Enter gauge, or set rows to 1.",
        )
    for name, gap in (("pitch", pitch if count > 1 else None), ("gauge", gauge if rows > 1 else None)):
        if gap is not None and (gap < 8.0 / 3.0 * d - 1e-9 or gap - hole < d - 1e-9):
            ctx.warn(
                "bolts_too_close", f"The {name} is below the least spacing: 2.67 d, and d clear between the holes."
            )
    if max(v["end_distance"], v["edge_distance"]) > min(12.0 * thick, 150.0):
        ctx.warn(
            "edge_too_far", "An edge distance is above 12 t or 150 mm. The parts may not stay in contact at the edge."
        )
    side = v["edge_distance"] if rows == 1 else min(v["edge_distance"], gauge / 2.0)
    slotted, limited = v["hole_type"] == "long_slot_across", v["deformation"] == "limited"
    unit = d * thick * fu / 1e3
    if v["through_bolt"] == "yes":
        if v["yield_strength"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the yield strength of the wall is missing. No result is returned.",
                hint="A bolt through a box or tube needs yield_strength.",
            )
        bearing = 1.8 * v["yield_strength"] * d * thick / 1e3
    elif slotted:
        bearing = 1.04 * unit
    elif limited:
        bearing = 1.25 * unit
    else:
        bearing = (2.5 if side / hole > 1.5 else 2.0) * unit

    def tearout(length):
        if slotted:
            return 1.04 * length / (2.0 * hole) * unit
        return 1.25 * length / (2.0 * hole) * unit if limited else 2.5 * length / (3.0 * hole) * unit

    end = min(bearing, tearout(v["end_distance"]))
    inner = min(bearing, tearout(pitch / 2.0)) if count > 1 else None
    total = rows * (end + (count - 1) * (inner or 0.0))
    out = {
        "design_strength": 0.75 * total,
        "allowable_strength": total / 2.0,
        "nominal_strength": total,
        "end_bolt_strength": end,
        "bearing_strength": bearing,
        "end_tearout": tearout(v["end_distance"]),
    }
    if inner is not None:
        out["inner_bolt_strength"], out["inner_tearout"] = inner, tearout(pitch / 2.0)
    best = out["design_strength"]
    if v["bolt_strength"] is not None:
        best = rows * (
            min(0.75 * end, v["bolt_strength"]) + (count - 1) * min(0.75 * (inner or 0.0), v["bolt_strength"])
        )
        out["group_strength"] = best
    if v["force"] is not None:
        out["use"] = v["force"] / best
        if out["use"] > 1.0:
            ctx.warn("strength_exceeded", "The factored force is above the design strength.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bearing and tearout at bolt holes in stainless steel (AISC 370-25)",
        version="1.0.0",
        summary="Strength of a stainless steel plate at its bolt holes, for bearing and tearout of the end bolts and inner bolts of a group, with or without a limit on the deformation of the holes, ANSI/AISC 370-25 section J3.10.",
        keywords=(
            "AISC 370",
            "stainless steel connection",
            "不锈钢连接 美标",
            "stainless bolt bearing strength",
            "stainless tearout",
            "stainless bolt hole deformation",
            "bearing 1.25dtFu",
            "through bolt HSS bearing",
            "AISC 370 J3.10",
            "不锈钢 螺栓 承压",
            "不锈钢 孔壁承压",
            "不锈钢 端距 撕裂",
        ),
        inputs=(
            Param("bolt_diameter", "Nominal diameter of the bolt.", unit="mm", symbol="d", **_POS, metric_thread=True),
            Param("hole_diameter", "Diameter of the hole. For a slot its width.", unit="mm", symbol="d_h", **_POS),
            Param("thickness", "Design thickness of the connected part.", unit="mm", symbol="t", **_POS),
            Param(
                "tensile_strength",
                "Specified minimum tensile strength of the connected part.",
                unit="MPa",
                symbol="F_u",
                **_POS,
            ),
            Param(
                "end_distance",
                "Distance from the centre of the end hole to the edge, along the force.",
                unit="mm",
                symbol="l_e",
                **_POS,
            ),
            Param(
                "edge_distance",
                "Distance from the centre of the hole to the edge, across the force.",
                unit="mm",
                symbol="l_s",
                **_POS,
            ),
            Param(
                "bolts_in_line",
                "Number of bolts along the force.",
                unit="1",
                symbol="n",
                whole=True,
                default=1,
                default_reason="One bolt.",
                **_POS,
            ),
            Param(
                "rows",
                "Number of bolt lines side by side.",
                unit="1",
                symbol="m",
                whole=True,
                default=1,
                default_reason="One line.",
                **_POS,
            ),
            Param("pitch", "Spacing of the bolts along the force.", unit="mm", symbol="s", required=False, **_POS),
            Param(
                "gauge", "Spacing of the bolt lines across the force.", unit="mm", symbol="g", required=False, **_POS
            ),
            Param(
                "hole_type",
                "other: standard, oversized and short-slotted holes, and long slots along the force. long_slot_across: long slot across the force.",
                kind="choice",
                choices=("other", "long_slot_across"),
                default="other",
                default_reason="Most joints.",
            ),
            Param(
                "deformation",
                "limited: the deformation of the holes at service load matters. not_limited: larger holes at service load are acceptable.",
                kind="choice",
                choices=("limited", "not_limited"),
                default="limited",
                default_reason="Safe and usual.",
            ),
            Param(
                "through_bolt",
                "yes: the bolt or rod passes through an unstiffened box or tube. The bearing is then for one wall.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="Plates in firm contact.",
            ),
            Param(
                "yield_strength",
                "Specified minimum yield stress of the wall. For through bolts.",
                unit="MPa",
                symbol="F_y",
                required=False,
                **_POS,
            ),
            Param(
                "bolt_strength",
                "Design shear strength of one bolt, LRFD, from mechanical/G-7739. The bolts and the holes are then combined.",
                unit="kN",
                symbol="φ·r_n",
                required=False,
                **_POS,
            ),
            Param(
                "force",
                "Factored force on the bolt group (LRFD).",
                unit="kN",
                symbol="V_u",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("design_strength", "Design strength of all holes, LRFD.", "kN", "φ·R_n"),
            Output("allowable_strength", "Allowable strength of all holes, ASD.", "kN", "R_n/Ω"),
            Output("group_strength", "Design strength of the group with the bolts, LRFD.", "kN", "φ·R_g"),
            Output("use", "Force over design strength.", "1", "U"),
            Output("nominal_strength", "Nominal strength of all holes.", "kN", "R_n"),
            Output("end_bolt_strength", "Nominal strength at an end bolt.", "kN", "r_e"),
            Output("inner_bolt_strength", "Nominal strength at an inner bolt.", "kN", "r_i"),
            Output("bearing_strength", "Nominal bearing strength at one hole.", "kN", "r_b", intermediate=True),
            Output("end_tearout", "Nominal tearout strength at an end bolt.", "kN", "r_te", intermediate=True),
            Output("inner_tearout", "Nominal tearout strength at an inner bolt.", "kN", "r_ti", intermediate=True),
        ),
        formulas=(
            "l_1 = l_e (end bolt) or s/2 (inner bolt), l_2 = min(l_s, g/2)",
            "limited: r_b = 1.25·d·t·F_u, r_t = 1.25·(l_1/(2·d_h))·d·t·F_u",
            "not limited: r_b = 2.5·d·t·F_u (l_2/d_h > 1.5), 2.0·d·t·F_u (otherwise)",
            "not limited: r_t = 2.5·(l_1/(3·d_h))·d·t·F_u",
            "long slot across: r_b = 1.04·d·t·F_u, r_t = 1.04·(l_1/(2·d_h))·d·t·F_u",
            "through bolt: r_b = 1.8·F_y·d·t",
            "r_e = min(r_b, r_t(l_e)), r_i = min(r_b, r_t(s/2))",
            "R_n = m·(r_e + (n − 1)·r_i), φ = 0.75, Ω = 2.00",
            "φ·R_g = m·(min(φ·r_e, φ·r_n) + (n − 1)·min(φ·r_i, φ·r_n))",
        ),
        assumptions=(
            "The force acts toward the end of the part and is shared by all bolts.",
            "All holes have the same size.",
        ),
        limitations=(
            "Oversized holes and slots along the force are only for slip-critical joints.",
            "The net section and block shear need their own checks, see mechanical/G-7742.",
            "The least edge distance of Table J3.2 is not checked.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 370-25, Specification for Structural Stainless Steel Buildings, December 8, 2025",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Sections J3.3, J3.5, J3.6, J3.10 and J7, equations J3-7a to J3-8c and J7-1",
                note="Bearing, tearout and least spacing. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
        ),
        related=(
            "mechanical/G-7739",
            "mechanical/G-7742",
            "mechanical/G-7732",
        ),
        formula=_formula,
    )
)
