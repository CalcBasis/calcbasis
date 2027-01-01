"""mechanical/B-601 — GB 50017 bolt holes, spacing, edge and end distance limits (11.5.1, table 11.5.1, table 11.5.2)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb_detailing import GB_50017_DETAILING

CALC_ID = "mechanical/B-601"

# slip-critical high-strength bolts, table 11.5.1: d: (standard hole, oversize hole, slot short, slot long) [mm]
HS_HOLES = {
    12.0: (13.5, 16.0, 13.5, 22.0),
    16.0: (17.5, 20.0, 17.5, 30.0),
    20.0: (22.0, 24.0, 22.0, 37.0),
    22.0: (24.0, 28.0, 24.0, 40.0),
    24.0: (26.0, 30.0, 26.0, 45.0),
    27.0: (30.0, 35.0, 30.0, 50.0),
    30.0: (33.0, 38.0, 33.0, 55.0),
}


def _formula(v, ctx):
    d0, t = v["hole_diameter"], v["plate_thickness"]
    edge, bolt = v["edge_type"], v["bolt_type"]
    out = {
        "min_spacing": 3.0 * d0,
        "max_spacing_outer": min(8.0 * d0, 12.0 * t),
        "max_spacing_inner_across": min(16.0 * d0, 24.0 * t),
        "max_spacing_inner_compression": min(12.0 * d0, 18.0 * t),
        "max_spacing_inner_tension": min(16.0 * d0, 24.0 * t),
        "min_end_distance": 2.0 * d0,
        "max_edge_distance": min(4.0 * d0, 8.0 * t),
    }
    if edge == "sheared" or bolt == "high_strength":
        out["min_edge_distance"] = 1.5 * d0
    else:
        out["min_edge_distance"] = 1.2 * d0
    d = v["bolt_diameter"]
    if d is not None:
        if bolt != "high_strength":
            ctx.warn("holes_for_high_strength", "Table 11.5.1 hole sizes are for slip-critical high-strength bolts.")
        row = next((r for size, r in HS_HOLES.items() if abs(size - d) <= 1e-6), None)
        if row is None:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: table 11.5.1 covers M12, M16, M20, M22, M24, M27 and M30 only.",
                hint="Leave bolt_diameter out to get the spacing limits only.",
            )
        out["standard_hole"], out["oversize_hole"], out["slot_short"], out["slot_long"] = row
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bolt spacing, edge distance limits and hole sizes (GB 50017)",
        version="1.0.0",
        summary=(
            "Gives the GB 50017-2017 table 11.5.2 limits for bolt and rivet layouts: minimum spacing 3 d0; "
            "maximum spacing 8 d0 or 12 t in outer rows and 16 d0 or 24 t, 12 d0 or 18 t in inner rows; minimum "
            "end distance 2 d0; minimum edge distance 1.5 d0 or 1.2 d0 by edge type and bolt; maximum edge "
            "distance 4 d0 or 8 t. With a bolt diameter it adds the table 11.5.1 standard, oversize and slotted "
            "hole sizes for slip-critical high-strength bolts."
        ),
        keywords=("GB 50017", "螺栓间距", "边距", "端距", "孔距容许值", "大圆孔", "槽孔", "hole size", "edge distance"),
        inputs=(
            Param(
                "hole_diameter",
                "Hole diameter d0 (short dimension for a slot).",
                unit="mm",
                symbol="d_0",
                hard_min=3.0,
                hard_max=110.0,
            ),
            Param(
                "plate_thickness",
                "Thickness t of the thinner outer plate.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "edge_type",
                "Edge perpendicular to the force: sheared (sheared or hand flame cut) or rolled (rolled, machine "
                "flame cut or sawn).",
                kind="choice",
                choices=("sheared", "rolled"),
                default="sheared",
                default_reason="The sheared edge gives the larger minimum, so it is safe when the edge type is unknown.",
            ),
            Param(
                "bolt_type",
                "high_strength: high-strength bolts; other: ordinary bolts or rivets.",
                kind="choice",
                choices=("high_strength", "other"),
            ),
            Param(
                "bolt_diameter",
                "Nominal bolt diameter, for the hole sizes of table 11.5.1. Optional.",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                metric_thread=True,
            ),
        ),
        outputs=(
            Output("min_spacing", "Minimum centre spacing in any direction.", "mm", "s_{min}"),
            Output("max_spacing_outer", "Maximum spacing in the outer row.", "mm", "s_{max,o}"),
            Output("max_spacing_inner_across", "Maximum spacing of inner rows across the force.", "mm", "s_{max,⊥}"),
            Output(
                "max_spacing_inner_compression",
                "Maximum spacing of inner rows along the force, member in compression.",
                "mm",
                "s_{max,c}",
            ),
            Output(
                "max_spacing_inner_tension",
                "Maximum spacing of inner rows along the force, member in tension.",
                "mm",
                "s_{max,t}",
            ),
            Output(
                "min_end_distance", "Minimum distance from the centre to the end along the force.", "mm", "e_{1,min}"
            ),
            Output(
                "min_edge_distance", "Minimum distance from the centre to the edge across the force.", "mm", "e_{2,min}"
            ),
            Output("max_edge_distance", "Maximum distance from the centre to any edge.", "mm", "e_{max}"),
            Output("standard_hole", "Standard hole diameter (table 11.5.1).", "mm", "d_{0,std}"),
            Output("oversize_hole", "Oversize hole diameter.", "mm", "d_{0,os}"),
            Output("slot_short", "Slot width.", "mm", "d_{0,s}"),
            Output("slot_long", "Slot length.", "mm", "l_{slot}"),
        ),
        formulas=(
            "s ≥ 3 d0; outer row s ≤ min(8 d0, 12 t); inner rows ≤ min(16 d0, 24 t), compression ≤ min(12 d0, 18 t)",
            "end ≥ 2 d0; edge ≥ 1.5 d0 (sheared edge or high-strength bolt) or 1.2 d0; edge ≤ min(4 d0, 8 t)",
        ),
        assumptions=("t is the thinner outer plate; d0 is the short dimension for a slotted hole.",),
        limitations=(
            "For high-strength bolts on edges of stiff members such as angles and channels, the maximum spacing "
            "may follow the inner row values (note 2 of the table).",
            "Hole sizes are for slip-critical high-strength bolts only; ordinary bolts have d0 = d + 0.2 to 0.5 mm "
            "(grade B) or d + 1.0 to 1.5 mm (grade C).",
        ),
        sources=(GB_50017_DETAILING,),
        related=("mechanical/B-28", "mechanical/B-29", "mechanical/B-600", "mechanical/B-403"),
        formula=_formula,
    )
)
