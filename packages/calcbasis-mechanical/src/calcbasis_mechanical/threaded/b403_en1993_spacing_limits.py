"""mechanical/B-403 — minimum and maximum end, edge distances and spacings of bolts, EN 1993-1-8 table 3.3."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._en1993 import EN_1993_1_8_2005

CALC_ID = "mechanical/B-403"


def _formula(v, ctx):
    d0, t, steel = v["hole_diameter"], v["plate_thickness"], v["steel"]
    out = {
        "min_end_distance": 1.2 * d0,
        "min_edge_distance": 1.2 * d0,
        "min_pitch": 2.2 * d0,
        "min_gauge": 2.4 * d0,
    }
    if steel == "weathering":
        out["max_edge_distance"] = max(8.0 * t, 125.0)
        out["max_pitch_compression"] = min(14.0 * t, 175.0)
        out["max_pitch_tension_outer"] = min(14.0 * t, 175.0)
        out["max_pitch_tension_inner"] = min(14.0 * t, 175.0)
        out["max_gauge"] = min(14.0 * t, 175.0)
        ctx.warn("weathering_steel", "Weathering steel: t is the thinner outer connected part.")
    else:
        out["max_pitch_compression"] = min(14.0 * t, 200.0)
        out["max_gauge"] = min(14.0 * t, 200.0)
        if steel == "exposed":
            out["max_edge_distance"] = 4.0 * t + 40.0
            out["max_pitch_tension_outer"] = min(14.0 * t, 200.0)
            out["max_pitch_tension_inner"] = min(28.0 * t, 400.0)
        else:
            ctx.warn(
                "no_edge_maximum",
                "Steel not exposed to weather or corrosion: no maximum end or edge distance, and no maximum pitch "
                "in tension members; the pitch maxima apply to compression members against local buckling.",
            )
    floors = (("max_pitch", out["min_pitch"]), ("max_gauge", out["min_gauge"]))
    tight = sorted(
        name for name, value in out.items() for key, floor in floors if name.startswith(key) and value < floor
    )
    if tight:
        ctx.warn(
            "limits_incompatible",
            "For this plate thickness and hole diameter a maximum is smaller than the matching minimum "
            f"({', '.join(tight)}): no spacing satisfies both. Use a thicker plate or a smaller bolt.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bolt spacing and edge distance limits (EN 1993-1-8)",
        version="1.2.0",
        summary=(
            "Gives the minimum end and edge distances (1.2 d0), pitch (2.2 d0) and gauge (2.4 d0) and the maximum "
            "edge distance and spacings of EN 1993-1-8 table 3.3: for steel exposed to weather or corrosion "
            "4t + 40 mm at edges, pitches up to the smaller of 14t and 200 mm (28t and 400 mm for inner rows in "
            "tension; for steel not exposed only the compression limits apply); for weathering steel the larger of 8t and 125 mm at edges and the smaller of 14t and "
            "175 mm for spacings."
        ),
        keywords=("maximum spacing", "edge distance", "pitch", "EN 1993-1-8 table 3.3", "螺栓间距", "边距", "孔距限值"),
        inputs=(
            Param("hole_diameter", "Hole diameter d0.", unit="mm", symbol="d_0", hard_min=3.0, hard_max=110.0),
            Param(
                "plate_thickness",
                "Thickness t of the thinner outer connected part.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "steel",
                "exposed: steel exposed to weather or other corrosive influences; protected: steel not exposed; "
                "weathering: weathering steel to EN 10025-5.",
                kind="choice",
                choices=("exposed", "protected", "weathering"),
                default="exposed",
                default_reason="Exposed steel gives the limiting maximum edge distance; choose protected only for indoor work.",
            ),
        ),
        outputs=(
            Output("min_end_distance", "Minimum end distance e1.", "mm", "e_{1,min}"),
            Output("min_edge_distance", "Minimum edge distance e2.", "mm", "e_{2,min}"),
            Output("min_pitch", "Minimum pitch p1.", "mm", "p_{1,min}"),
            Output("min_gauge", "Minimum gauge p2.", "mm", "p_{2,min}"),
            Output("max_edge_distance", "Maximum end or edge distance.", "mm", "e_{max}"),
            Output("max_pitch_compression", "Maximum pitch p1 in compression members.", "mm", "p_{1,max}"),
            Output("max_pitch_tension_outer", "Maximum pitch p1 of outer rows in tension members.", "mm", "p_{1,0}"),
            Output("max_pitch_tension_inner", "Maximum pitch p1 of inner rows in tension members.", "mm", "p_{1,i}"),
            Output("max_gauge", "Maximum gauge p2.", "mm", "p_{2,max}"),
        ),
        formulas=(
            "e1, e2 ≥ 1.2 d0; p1 ≥ 2.2 d0; p2 ≥ 2.4 d0",
            "exposed: e ≤ 4t + 40; p1, p2 ≤ min(14t, 200); inner rows in tension p1 ≤ min(28t, 400)",
            "weathering: e ≤ max(8t, 125); p ≤ min(14t, 175)",
        ),
        assumptions=("Normal round holes; the minima are those for which the bearing formulas apply.",),
        limitations=(
            "Plate buckling between fasteners in compression (EN 1993-1-1) and staggered rows, which allow a "
            "smaller line pitch with a minimum 2.4 d0 between fasteners, need their own check.",
            "Written from EN 1993-1-8:2005; national annexes may differ.",
        ),
        sources=(EN_1993_1_8_2005,),
        related=("mechanical/B-21", "mechanical/B-19", "mechanical/B-404"),
        formula=_formula,
    )
)
