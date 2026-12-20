"""mechanical/G-9107 — horizontal diaphragm as a simple beam: chord force, unit shear and collector force."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-9107"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

STATICS = Source(
    title="Floor or roof diaphragm treated as a simply supported deep beam (statics)",
    license_status="own_derivation",
    note="Uniform lateral load w on a diaphragm of span L between two supporting lines (walls or braced frames) and "
    "depth b: end reaction R = wL/2, moment M = wL²/8, chord force C = T = M/b, unit shear at the support "
    "v = R/b. If the vertical element on a support line is only L_w long, a collector (drag strut) gathers the "
    "diaphragm shear along the rest of the line: with the element at one end of the line the collector force at "
    "the element is v·(b − L_w); with the element centred it is v·(b − L_w)/2. Element unit shear R/L_w. "
    "Equilibrium only.",
)


def _formula(v, ctx):
    w, span, b = v["lateral_load"], v["span"], v["depth"]
    lw = v["wall_length"] if v["wall_length"] is not None else b
    if lw > b:
        raise CalcError("invalid_value", "The wall or frame length exceeds the diaphragm depth.",
                        hint="wall_length must not exceed depth.")  # fmt: skip
    r = w * span / 2.0
    m = w * span**2 / 8.0
    vs = r / b
    gap = b - lw
    collector = vs * gap if v["wall_position"] == "end" else vs * gap / 2.0
    if span / b > 4.0:
        ctx.warn("slender_diaphragm", f"L/b = {span / b:.1f}: a diaphragm this slender may not act as a rigid deep "
                 "beam; check its deflection.")  # fmt: skip
    return {
        "reaction": r,
        "moment": m,
        "chord_force": m / b,
        "unit_shear": vs,
        "collector_force": collector,
        "wall_unit_shear": r / lw,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Floor and roof diaphragm chord and collector forces",
        version="1.0.0",
        summary=(
            "Treats a horizontal diaphragm under a uniform lateral load as a simply supported deep beam between "
            "two supporting lines: reaction, moment, chord tension and compression, unit shear at the supports, "
            "and the collector (drag strut) force where the wall or braced frame is shorter than the support line."
        ),
        keywords=(
            "diaphragm chord force",
            "collector force",
            "drag strut",
            "roof diaphragm",
            "unit shear diaphragm",
            "水平隔板 弦杆力",
            "集力杆",
            "屋盖 水平支撑 弦杆",
        ),
        inputs=(
            Param(
                "lateral_load",
                "Uniform lateral load along the span (wind or seismic).",
                unit="kN/m",
                symbol="w",
                **_POS,
            ),
            Param("span", "Distance between the two supporting lines.", unit="m", symbol="L", **_POS),
            Param("depth", "Diaphragm depth, measured along the supporting lines.", unit="m", symbol="b", **_POS),
            Param(
                "wall_length",
                "Length of the wall or braced frame on a supporting line; leave empty for full length.",
                unit="m",
                symbol="L_w",
                required=False,
                **_POS,
            ),
            Param(
                "wall_position",
                "end: the wall or frame sits at one end of the line. centre: in the middle.",
                kind="choice",
                choices=("end", "centre"),
                required=False,
                default="end",
                default_reason="Gives the larger collector force.",
            ),
        ),  # fmt: skip
        outputs=(
            Output("chord_force", "Chord tension and compression at mid-span.", "kN", "C = T"),
            Output("unit_shear", "Diaphragm shear per unit length at the support.", "kN/m", "v"),
            Output("collector_force", "Largest collector force on the support line.", "kN", "F_col"),
            Output("wall_unit_shear", "Shear per unit length in the wall or frame.", "kN/m", "v_w"),
            Output("reaction", "End reaction on each supporting line.", "kN", "R"),
            Output("moment", "Diaphragm moment at mid-span.", "kN*m", "M", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "R = wL/2,   M = wL²/8,   C = T = M/b",
            "v = R/b,   v_w = R/L_w",
            "F_col = v·(b − L_w)  (end)   or   v·(b − L_w)/2  (centre)",
        ),
        assumptions=("Flexible diaphragm spanning simply between two lines; uniform load; chords at the edges.",),
        limitations=(
            "Openings, continuous diaphragms, torsion of rigid diaphragms and the diaphragm strength are not covered.",
        ),  # fmt: skip
        sources=(STATICS,),
        related=("mechanical/G-9104",),
        formula=_formula,
    )
)
