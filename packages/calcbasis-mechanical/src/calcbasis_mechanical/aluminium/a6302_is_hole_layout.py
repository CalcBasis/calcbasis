"""mechanical/A-6302 — hole clearance, spacing and edge distance (IS 8147:1976)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import EPS, choice, positive
from ._is8147 import IS_NOTE, is8147

CALC_ID = "mechanical/A-6302"


def _formula(v, ctx):
    size, t = v["diameter"], v["outer_thickness"]
    large = size >= 12.0 * (1.0 - EPS)
    if v["fastener"] == "close_bolt":
        play = 0.13
    elif v["fastener"] == "steel_rivet":
        play = 1.6 if large else 0.8
    else:
        play = 0.8 if large else 0.4
    pull = v["member"] == "tension"
    row = min((16.0 if pull else 8.0) * t, 200.0)
    edge_row = min(8.0 * t, 100.0)
    most = min((32.0 if pull else 20.0) * t, 300.0)
    if v["staggered"] == "yes":
        row, edge_row = 1.5 * row, 1.5 * edge_row
    sheared = 3.0 if v["edge"] == "sheared" else 0.0
    out = {
        "clearance": play,
        "largest_hole": size + play,
        "least_spacing": 2.5 * size,
        "largest_spacing": min(row, most),
        "largest_edge_spacing": min(edge_row, most),
        "least_edge_distance": 1.5 * size + sheared,
        "full_edge_distance": 2.0 * size + sheared,
    }
    if out["largest_spacing"] < out["least_spacing"]:
        ctx.warn("no_spacing", "The plate is too thin: the largest spacing is below the least spacing.")
    checks = (
        ("hole_diameter", v["hole_diameter"], None, out["largest_hole"]),
        ("spacing", v["spacing"], out["least_spacing"], out["largest_spacing"]),
        ("edge_distance", v["edge_distance"], out["least_edge_distance"], None),
    )
    for name, value, low, high in checks:
        if value is None:
            continue
        if low is not None and value < low * (1.0 - EPS):
            ctx.warn(name, f"The value of {name} is too small.")
        if high is not None and value > high * (1.0 + EPS):
            ctx.warn(name, f"The value of {name} is too large.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hole clearance, spacing and edge distance of aluminium bolts and rivets (IS 8147)",
        version="1.0.0",
        summary=(
            "Largest hole, spacing limits and edge distances for bolts and rivets in aluminium structures, by IS 8147."
        ),
        keywords=(
            "IS 8147 hole clearance bolts rivets table 14",
            "aluminium bolt spacing edge distance limits",
            "maximum pitch rivets aluminium 16t 200 mm",
            "铝合金 印标 孔径 孔隙",
            "铝合金 IS 8147 螺栓 间距 边距",
        ),
        inputs=(
            choice(
                "fastener",
                "close_bolt (close-fitting), bolt, aluminium_rivet, or steel_rivet (also stainless).",
                "close_bolt",
                "bolt",
                "aluminium_rivet",
                "steel_rivet",
            ),
            positive("diameter", "Nominal diameter of the fastener.", "mm", "d", metric_thread=True),
            positive("outer_thickness", "Thickness of the thinnest outer plate.", "mm", "t"),
            choice(
                "member",
                "tension for a tie, compression for members in compression or shear.",
                "tension",
                "compression",
            ),
            choice(
                "staggered",
                "yes if fasteners are staggered on lines at most 75 mm apart.",
                "no",
                "yes",
                default="no",
                default_reason="Fasteners in a square pattern.",
            ),
            choice(
                "edge",
                "smooth for extruded, rolled or machined edges, sheared for cut edges.",
                "smooth",
                "sheared",
                default="smooth",
                default_reason="Extruded and machined edges are common.",
            ),
            positive("hole_diameter", "Planned hole, for a check.", "mm", "d_h", required=False),
            positive("spacing", "Planned spacing along the force, for a check.", "mm", "s", required=False),
            positive("edge_distance", "Planned edge distance, for a check.", "mm", "e", required=False),
        ),
        outputs=(
            Output("largest_hole", "Largest hole.", "mm", "d_h,max"),
            Output("clearance", "Largest clearance.", "mm", "Δ"),
            Output("least_spacing", "Least spacing.", "mm", "s_min"),
            Output("largest_spacing", "Largest spacing along the force.", "mm", "s_max"),
            Output("largest_edge_spacing", "Largest spacing on a line beside an edge of an outer plate.", "mm", "s_e"),
            Output("least_edge_distance", "Least edge distance.", "mm", "e_min"),
            Output("full_edge_distance", "Edge distance for the full bearing stress.", "mm", "e_2"),
        ),
        formulas=(
            "Δ = 0.13 mm close-fitting bolts",
            "Δ = 0.4 mm (d < 12 mm) or 0.8 mm for other bolts and aluminium rivets",
            "Δ = 0.8 mm (d < 12 mm) or 1.6 mm for steel rivets",
            "s_min = 2.5·d",
            "tension: s_max = min(16·t, 200 mm); compression, shear: min(8·t, 200 mm)",
            "s_e = min(8·t, 100 mm); staggered: both limits 1.5 times",
            "never above min(32·t, 300 mm) in tension or min(20·t, 300 mm) in compression",
            "e_min = 1.5·d, e_2 = 2·d, sheared edges 3 mm more",
        ),
        assumptions=("Spacing is measured between centres, edge distance from the centre to the edge.",),
        limitations=(
            IS_NOTE,
            "Bolts under fluctuating loads other than wind must be close-fitting.",
            ("Bolts should have at least 8 mm in shear and 12 mm in tension; the lowest values are 6 mm and 10 mm."),
            "Hollow rivets: follow the manufacturer.",
        ),
        sources=(is8147("9.2.2 and table 14", "Details of bolts and rivets."),),
        related=(
            "mechanical/A-6301",
            "mechanical/A-6006",
            "mechanical/A-6106",
        ),
        formula=_formula,
    )
)
