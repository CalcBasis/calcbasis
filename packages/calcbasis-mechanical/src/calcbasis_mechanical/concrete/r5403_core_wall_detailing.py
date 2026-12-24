"""mechanical/R-5403 — Core wall in an earthquake: bars and ends (JGJ 3)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    gb55008,
    jgj3,
)
from ._wall import SCOPE_WALL, ZONE

CALC_ID = "mechanical/R-5403"


def _formula(v, ctx):
    thick, length = v["thickness"], v["length"]
    bottom = v["zone"] == "bottom"
    if length < 4.0 * thick:
        ctx.warn("column_like", "The wall is shorter than 4 times its thickness. Design it like a frame column, 9.1.8.")
    if v["place"] == "outer_opening" and length < 1200.0:
        ctx.warn("narrow_pier", "A piece of wall between openings should be at least 1.2 m long, 9.1.8.")
    least_thick = 160.0 if v["place"] == "inner" else 200.0
    share = 0.30 if bottom else 0.25
    need = share / 100.0 * thick * 1000.0
    result = {
        "least_thickness": least_thick,
        "least_ratio": share,
        "least_bars": need,
        "least_bars_per_face": need / v["layers"],
        "opening_distance": max(500.0, thick),
    }
    uses = [least_thick / thick]
    if v["place"] == "corner" and bottom:
        result["held_length"] = length / 4.0
    for name in ("horizontal_bars", "vertical_bars"):
        if v[name] is not None:
            uses.append(need / v[name])
    result["utilization"] = 100.0 * max(uses)
    if max(uses) > 1.0 + 1e-9:
        ctx.warn("too_weak", "The wall is too thin or has too few bars.")
    if v["place"] == "corner" and not bottom:
        ctx.warn(
            "held_ends_above",
            "The corners of the core keep held ends above the bottom zone too. Find their length with the page for held ends of walls (R-5103).",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Core wall in an earthquake: bars and ends (JGJ 3)",
        version="1.0.0",
        summary="Least thickness, least bars and the length of the held ends of the walls of a concrete core in a tall building, to JGJ 3, 9.1.7, 9.1.8 and 9.2.2.",
        keywords=(
            "core wall",
            "tube",
            "tall building",
            "distributed bars",
            "boundary element",
            "corner wall",
            "JGJ 3",
            "核心筒",
            "筒体",
            "墙体配筋率",
            "约束边缘构件",
            "角部墙体",
            "抗震构造",
        ),
        inputs=(
            ZONE,
            Param(
                "place",
                "corner: wall at a corner of the core. outer: other wall in the outside line. outer_opening: piece of the outside wall between openings. inner: wall inside the core.",
                kind="choice",
                choices=("corner", "outer", "outer_opening", "inner"),
            ),
            positive("thickness", "Thickness of the wall.", "mm", "b_w"),
            positive("length", "Length of this piece of wall in plan.", "mm", "h_w"),
            Param(
                "layers",
                "Layers of bars in the thickness.",
                unit="1",
                symbol="n_l",
                whole=True,
                hard_min=2,
                hard_max=6,
                default=2,
                default_reason="one at each face",
            ),
            positive(
                "horizontal_bars",
                "Area of the horizontal bars of all layers per metre of height.",
                "mm**2/m",
                "a_h",
                False,
            ),
            positive(
                "vertical_bars", "Area of the vertical bars of all layers per metre of length.", "mm**2/m", "a_v", False
            ),
        ),
        outputs=(
            Output("least_thickness", "Least thickness of the wall.", "mm", "b_min"),
            Output("least_ratio", "Least ratio of the bars in each direction.", "percent", "ρ_min"),
            Output("least_bars", "Least area of the bars in each direction, all layers.", "mm**2/m", "a_min"),
            Output("least_bars_per_face", "The same for one layer.", "mm**2/m", "a_1"),
            Output("held_length", "Length of the held end at a corner of the core.", "mm", "l_c"),
            Output("opening_distance", "Least distance of an opening from the inner face of a corner.", "mm", "c_o"),
            Output("utilization", "The worst of thickness and bars.", "percent", "η"),
        ),
        formulas=(
            "b_min = 200 mm (outside walls), 160 mm (inside walls)",
            "bottom zone: ρ_min = 0.30 %; above: ρ_min = 0.25 %",
            "a_min = ρ_min·b_w, a_1 = a_min/n_l",
            "corner, bottom zone: l_c = h_w/4",
            "c_o = max(500 mm, b_w)",
        ),
        assumptions=(
            "The rule of 0.30 % is for the main walls of the core. The page uses it for all walls in the bottom zone.",
        ),
        limitations=(
            SCOPE_WALL,
            "For buildings with a core that are designed for earthquakes, seismic grades one to three.",
            "The walls must also be stable, stay below the limit of the axial force and carry their bending and shear. Those checks are on other pages.",
            "In the held end at the corner of the core, use mainly closed links instead of single ties.",
        ),
        sources=(
            jgj3("9.1.7, 9.1.8 and 9.2.2", "Thickness, openings, bars and corners."),
            gb55008("4.4.7", "Least bars above the bottom zone."),
        ),
        related=(
            "mechanical/R-5103",
            "mechanical/R-5102",
            "mechanical/R-5401",
            "mechanical/R-5105",
        ),
        formula=_formula,
    )
)
