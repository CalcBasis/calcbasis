"""mechanical/A-6103 — hole spacings and edge distances in aluminium (EN 1999-1-1)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, EPS, choice, en1999, positive

CALC_ID = "mechanical/A-6103"


def _limits(v):
    hole, plate = v["hole_diameter"], v["plate_thickness"]
    exposed, inner = v["exposure"] == "exposed", v["line"] == "inner"
    staggered = v["pattern"] == "staggered"
    least = {"end": 1.2 * hole, "edge": 1.2 * hole, "pitch": 2.2 * hole, "row": (1.2 if staggered else 2.4) * hole}
    if staggered:
        least["pitch"] = 2.4 * hole
    margin = 4.0 * plate + 40.0 if exposed else max(12.0 * plate, 150.0)
    row = min(14.0 * plate, 200.0)
    if v["member"] == "compression":
        pitch = row
    else:
        pitch = min(28.0 * plate, 400.0) if inner else row
        pitch *= 1.0 if exposed else 1.5
    return least, {"end": margin, "edge": margin, "pitch": pitch, "row": row}


def _formula(v, ctx):
    least, most = _limits(v)
    free = v["member"] == "tension" and v["exposure"] == "protected"
    use = 0.0
    for key, name in (("end", "end_distance"), ("edge", "edge_distance"), ("pitch", "pitch"), ("row", "row_spacing")):
        value = v[name]
        if value is None:
            continue
        ratio = least[key] / value if value > 0.0 else float("inf")
        if value <= 0.0 or ratio > 1.0 + EPS:
            ctx.warn("below_minimum", f"{name} is below the minimum of {least[key]:.1f} mm.")
        if not free:
            ratio = max(ratio, value / most[key])
            if value > most[key] * (1.0 + EPS):
                ctx.warn("above_maximum", f"{name} is above the maximum of {most[key]:.1f} mm.")
        use = max(use, ratio)
    out = {"utilization": use}
    for key in least:
        out[f"min_{key}"] = least[key]
        out[f"max_{key}"] = most[key]
    return out


def _distance(name, description, symbol, required=True):
    return positive(name, description, "mm", symbol, required=required)


register(
    Calculation(
        id=CALC_ID,
        name="Spacings and edge distances of holes in aluminium (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Smallest and largest end distances, edge distances and spacings of bolt and rivet holes in aluminium by "
            "Eurocode 9, with a check of your layout."
        ),
        keywords=(
            "minimum edge distance bolt aluminium Eurocode 9",
            "hole spacing aluminum 2.2 d0 1.2 d0",
            "table 8.2 EN 1999 spacing",
            "欧标铝合金 孔距 边距",
            "EN 1999 螺栓间距 端距 铝板",
        ),
        inputs=(
            positive("hole_diameter", "Hole diameter.", "mm", "d_0"),
            positive("plate_thickness", "Thickness of the thinner outer plate.", "mm", "t"),
            _distance("end_distance", "Distance from the hole centre to the end, along the force.", "e_1"),
            _distance("edge_distance", "Distance from the hole centre to the edge, across the force.", "e_2"),
            _distance("pitch", "Spacing along the force; leave out with one bolt in a line.", "p_1", False),
            _distance("row_spacing", "Spacing of the lines across the force; leave out with one line.", "p_2", False),
            choice("member", "Force in the connected part.", "tension", "compression"),
            choice(
                "exposure",
                "exposed: open to the weather or other corrosive influences.",
                "exposed",
                "protected",
                default="exposed",
                default_reason="Gives the tighter limits.",
            ),
            choice(
                "line",
                "Line of bolts for the largest spacing in tension members.",
                "outer",
                "inner",
                default="outer",
                default_reason="Gives the tighter limit.",
            ),
            choice(
                "pattern",
                "Holes side by side or staggered. In a staggered pattern the pitch is the smallest distance between "
                "two holes.",
                "regular",
                "staggered",
                default="regular",
                default_reason="Usual layout.",
            ),
        ),
        outputs=(
            Output("utilization", "Largest ratio to a limit that applies; at most 1.", "1", "U"),
            Output("min_end", "Smallest end distance.", "mm", "e_1,min"),
            Output("max_end", "Largest end distance.", "mm", "e_1,max"),
            Output("min_edge", "Smallest edge distance.", "mm", "e_2,min"),
            Output("max_edge", "Largest edge distance.", "mm", "e_2,max"),
            Output("min_pitch", "Smallest spacing along the force.", "mm", "p_1,min"),
            Output("max_pitch", "Largest spacing along the force.", "mm", "p_1,max"),
            Output("min_row", "Smallest spacing of the lines.", "mm", "p_2,min"),
            Output("max_row", "Largest spacing of the lines.", "mm", "p_2,max"),
        ),
        formulas=(
            "e_1,min = e_2,min = 1.2·d_0, p_1,min = 2.2·d_0, p_2,min = 2.4·d_0",
            "staggered: p_1,min = 2.4·d_0, p_2,min = 1.2·d_0",
            "e_1,max = e_2,max = 4·t + 40 (exposed), max(12·t, 150) (protected)",
            "compression: p_1,max = min(14·t, 200); p_2,max = min(14·t, 200)",
            "tension, exposed: p_1,max = min(14·t, 200) (outer line), min(28·t, 400) (inner line)",
            "tension, protected: 1.5 times these values of p_1,max",
            "U = max(minimum/value, value/maximum)",
        ),
        assumptions=(
            "Round holes. In protected tension members the largest values are guidance only, so U leaves them out.",
        ),
        limitations=(
            EN_NOTE,
            "At these smallest distances the bearing resistance is low. The usual values are e_1 = 2·d_0, "
            "e_2 = 1.5·d_0, p_1 = 2.5·d_0 and p_2 = 3·d_0.",
            "In compression members also check buckling of the plate between bolts, unless p_1/t is below 9·ε, and of "
            "the free edge.",
        ),
        sources=(en1999("8.5.1 and table 8.2", "Smallest and largest spacings and distances."),),
        related=("mechanical/A-6101", "mechanical/A-6106", "mechanical/A-6007"),
        formula=_formula,
    )
)
