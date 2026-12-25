"""mechanical/A-9306 — first size of aluminium trusses (mechanics)."""

from __future__ import annotations

from math import cos, hypot, inf, radians, sin

from calcbasis import Calculation, Output, Source, register

from ._en1999 import choice, load, need, passes, positive

CALC_ID = "mechanical/A-9306"


def _formula(v, ctx):
    chords, height, span = v["chords"], v["height"], v["span"]
    even, point = v["line_load"] + v["own_weight"], v["midpoint_load"]
    moment = even * span**2 / 8.0e6 + point * span / 4.0e3
    shear = even * span / 2.0e3 + point / 2.0
    lean, planes = 1.0, 1.0
    if chords == "three":
        lean = height / hypot(height, need(v, "width", "A truss with three chords") / 2.0)
    if chords != "two":
        planes = 2.0
    share = {"two": 1.0, "three": 1.0, "four": 0.5}[chords]
    angle = radians(v["brace_angle"])
    axial = share * moment * 1.0e3 / height
    brace = shear / (planes * lean * sin(angle))
    out = {"moment": moment, "shear": shear, "chord_force": axial, "brace_force": brace}
    inertia = {"two": 0.5, "three": 2.0 / 3.0, "four": 1.0}[chords] * v["chord_area"] * height**2
    young = v["youngs_modulus"]
    sag = 5.0 * even * span**4 / (384.0 * young * inertia) + point * 1.0e3 * span**3 / (48.0 * young * inertia)
    if v["brace_area"] is not None:
        rigid = planes * lean**2 * young * v["brace_area"] * sin(angle) ** 2 * cos(angle)
        out["shear_deflection"] = even * span**2 / (8.0 * rigid) + point * 1.0e3 * span / (4.0 * rigid)
        sag += out["shear_deflection"]
    out |= {"deflection": sag, "inertia": inertia, "slope_ratio": span / sag if sag else None}
    uses = [axial / v["chord_resistance"]]
    if v["brace_resistance"] is not None:
        uses.append(brace / v["brace_resistance"])
    if v["deflection_ratio"] is not None:
        uses.append(sag * v["deflection_ratio"] / span)
    free = min(v["chord_resistance"] * height / share / 1.0e3, inf)
    left = free - point * span / 4.0e3 - v["own_weight"] * span**2 / 8.0e6
    out["even_load_of_chords"] = max(0.0, left) * 8.0e6 / span**2
    out["utilization"] = max(uses)
    passes(ctx, out["utilization"], "The truss")
    return {k: x for k, x in out.items() if x is not None}


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium truss with two, three or four chords, first size",
        version="1.0.0",
        summary=(
            "Chord and brace forces, deflection and largest even load of a simply supported aluminium "
            "truss, such as a stage or exhibition truss."
        ),
        keywords=(
            "aluminium stage truss load chord force",
            "box truss triangular truss allowable load deflection",
            "exhibition truss aluminum quick check",
            "铝合金 桁架 舞台 初选",
            "铝桁架 弦杆轴力 挠度 展架",
        ),
        inputs=(
            choice(
                "chords",
                "two for a flat ladder, three for a triangle with one chord on one side, four for a box.",
                "two",
                "three",
                "four",
            ),
            positive("span", "Span between supports.", "mm", "L"),
            positive("height", "Distance of the chord centres, vertical.", "mm", "h"),
            positive(
                "width",
                "Distance of the chord centres, horizontal; needed for three chords.",
                "mm",
                "b",
                required=False,
            ),
            load("line_load", "Even load.", "kN/m", "q"),
            load(
                "own_weight",
                "Own weight of the truss.",
                "kN/m",
                "g",
                default=0.0,
                default_reason="Included in line_load.",
            ),
            load("midpoint_load", "Point load at midspan.", "kN", "P", default=0.0, default_reason="No point load."),
            positive("chord_area", "Area of one chord.", "mm**2", "A_c"),
            positive(
                "chord_resistance",
                ("Resistance of one chord with welds and couplers; the smallest for tension and compression."),
                "kN",
                "N_c",
            ),
            positive(
                "brace_angle",
                "Angle between brace and chord.",
                "deg",
                "θ",
                hard_max=90.0,
                default=45.0,
                default_reason="Usual for stage trusses.",
            ),
            positive(
                "brace_area", "Area of one brace, for its part of the deflection.", "mm**2", "A_b", required=False
            ),
            positive("brace_resistance", "Resistance of one brace with its welds.", "kN", "N_b", required=False),
            positive("deflection_ratio", "Number n of a limit L/n.", "1", "n", required=False),
            positive(
                "youngs_modulus",
                "Elastic modulus of the aluminium.",
                "MPa",
                "E",
                default=70000.0,
                default_reason="Value of GB 50429 and EN 1999-1-1 for all wrought alloys.",
            ),
        ),
        outputs=(
            Output("utilization", "Largest utilization; at most 1.", "1", "U"),
            Output("chord_force", "Force in the most loaded chord.", "kN", "N_Ed"),
            Output("brace_force", "Force in the most loaded brace.", "kN", "D_Ed"),
            Output("moment", "Moment at midspan.", "kN*m", "M"),
            Output("shear", "Shear at the supports.", "kN", "V"),
            Output("deflection", "Deflection at midspan.", "mm", "δ"),
            Output("shear_deflection", "Part of it from the braces.", "mm", "δ_s"),
            Output("slope_ratio", "Span over deflection.", "1", "L/δ"),
            Output("inertia", "Second moment of area of the chords.", "mm**4", "I"),
            Output(
                "even_load_of_chords",
                "Even load that brings the chords to their resistance, with the point load as entered.",
                "kN/m",
                "q_max",
            ),
        ),
        formulas=(
            "M = (q + g)·L²/8 + P·L/4, V = (q + g)·L/2 + P/2",
            "N_Ed = M/h (two, three chords), M/(2·h) (four)",
            "D_Ed = V/(m·c·sin θ); m = 1 (two), 2 (three, four)",
            "c = h/√(h² + b²/4) for three chords, otherwise 1",
            "I = A_c·h²·k; k = 1/2 (two), 2/3 (three), 1 (four)",
            "δ = 5·(q + g)·L⁴/(384·E·I) + P·L³/(48·E·I) + δ_s",
            "δ_s = ((q + g)·L²/8 + P·L/4)/S, S = m·c²·E·A_b·sin²θ·cos θ",
            "q_max = 8·(N_c·M/N_Ed − P·L/4)/L² − g",
            "U = max(N_Ed/N_c, D_Ed/N_b, n·δ/L)",
        ),
        assumptions=(
            "One brace carries the shear at each section of a plane (zigzag braces).",
            "Loads act at the nodes; the chords have no local bending.",
            "The compression chords are held sideways.",
        ),
        limitations=(
            "Loads between nodes bend the chord: check it with A-4101.",
            "Couplers, pins and slings often rule. The makers' load tables come first.",
            "Side buckling of the whole truss and uneven loads are not covered.",
        ),
        sources=(
            Source(
                title="Statics of a parallel-chord truss on two supports (own derivation)",
                license_status="own_derivation",
                note=(
                    "The chords carry the moment, the braces the shear. The deflection adds the strain of chords "
                    "and braces as for a beam with shear strain."
                ),
            ),
        ),
        related=(
            "mechanical/G-9002",
            "mechanical/G-9003",
            "mechanical/A-2201",
        ),
        formula=_formula,
    )
)
