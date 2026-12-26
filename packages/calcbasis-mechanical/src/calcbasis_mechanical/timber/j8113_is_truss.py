"""mechanical/J-8113 — timber roof truss: proportions and chord forces (SP 33)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import is883, is2366, scope_error, sp33

CALC_ID = "mechanical/J-8113"


_HEIGHTS = {
    "double_pitched": (1.0 / 8.0, 7.0 / 20.0),
    "mono_pitched": (1.0 / 4.0, 7.0 / 10.0),
    "parallel": (0.1, 1.0 / 6.0),
}


def _formula(v, ctx):
    span, height, count, shape = v["span"], v["height"], v["panels"], v["shape"]
    if shape == "double_pitched" and count % 2:
        raise scope_error(CALC_ID, "a truss with a ridge needs an even number of panels.", "Add a panel.")
    run = span / 2.0 if shape == "double_pitched" else span
    slope = 0.0 if shape == "parallel" else math.atan(height / run)
    panel = span / count / math.cos(slope)
    point = v["roof_load"] * v["truss_spacing"] * panel
    if shape == "parallel":
        top = bottom = count * point * span / (8.0 * height)
    else:
        lift = (count - 1) * point / 2.0
        top, bottom = lift / math.sin(slope), lift / math.tan(slope)
    low, high = _HEIGHTS[shape]
    if not low * (1.0 - 1e-9) <= height / span <= high * (1.0 + 1e-9):
        ctx.warn("unusual_height", "The height is outside the usual range for this shape.")
    if span >= 6.0:
        near, far = (3.0, 4.5) if span <= 20.0 else (5.0, 6.0)
        if not near * (1.0 - 1e-9) <= v["truss_spacing"] <= far * (1.0 + 1e-9):
            ctx.warn("unusual_spacing", f"For this span trusses {near:g} to {far:g} m apart are the most economical.")
    if v["longest_panel"] is not None and panel > v["longest_panel"] * (1.0 + 1e-9):
        ctx.warn("long_panel", "The panels are longer than the roof sheets allow.")
    return {
        "panel_length": panel,
        "panel_load": point,
        "reaction": count * point / 2.0,
        "top_chord_force": top,
        "bottom_chord_force": bottom,
        "slope": math.degrees(slope),
        "height_ratio": height / span,
        "least_height": low * span,
        "largest_height": high * span,
        "camber": 1000.0 * span / (200.0 if v["timber"] == "seasoned" else 100.0),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Timber roof truss: proportions and chord forces (SP 33)",
        version="1.0.0",
        summary="Usual height and spacing of timber roof trusses, load on each panel point, the largest chord forces, and the camber to build in.",
        keywords=(
            "roof truss",
            "timber truss",
            "span to depth",
            "panel length",
            "chord force",
            "camber",
            "木屋架",
            "木桁架",
            "选型",
            "节间",
            "高跨比",
            "起拱",
            "SP 33",
            "timber",
            "India",
            "Indian standard",
            "木结构",
            "印度规范",
        ),
        inputs=(
            Param(
                "shape",
                "double_pitched: ridge in the middle. mono_pitched: one slope. parallel: flat, level chords.",
                kind="choice",
                choices=("double_pitched", "mono_pitched", "parallel"),
            ),
            Param("span", "Span of the truss.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param("height", "Height of the truss.", unit="m", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "panels",
                "Equal panels of the whole top chord.",
                symbol="n",
                required=True,
                hard_min=2.0,
                hard_max=60.0,
                whole=True,
            ),
            Param(
                "truss_spacing",
                "Distance between trusses.",
                unit="m",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "roof_load",
                "Vertical load on each square metre of the sloping roof, with the truss.",
                unit="kN/m**2",
                symbol="q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "longest_panel",
                "Longest panel that the roof sheets allow.",
                unit="m",
                symbol="a_max",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "timber",
                "seasoned or unseasoned, for the camber.",
                kind="choice",
                choices=("seasoned", "unseasoned"),
                required=False,
                default="seasoned",
                default_reason="dry timber",
            ),
        ),
        outputs=(
            Output("panel_length", "Length of a panel of the top chord.", "m", "a"),
            Output("panel_load", "Load on an inner panel point.", "kN", "P"),
            Output("reaction", "Reaction at each support.", "kN", "R"),
            Output("top_chord_force", "Largest compression in the top chord.", "kN", "C"),
            Output("bottom_chord_force", "Largest tension in the bottom chord.", "kN", "T"),
            Output("slope", "Slope of the roof.", "deg", "α"),
            Output("height_ratio", "Height over span.", "1", "r"),
            Output("least_height", "Smallest usual height.", "m", "h_min"),
            Output("largest_height", "Largest usual height.", "m", "h_max"),
            Output("camber", "Camber at the middle of the bottom chord.", "mm", "c"),
        ),
        formulas=(
            "P = q·s·a, R = n·P/2",
            "pitched: C = (R - P/2)/sin α, T = (R - P/2)/tan α",
            "parallel: C = T = n·P·L/(8·h)",
            "double pitch: h = L/8 to 7·L/20",
            "mono pitch: h = L/4 to 7·L/10",
            "parallel: h = L/10 to L/6",
            "c = L/200, or L/100 for unseasoned wood",
        ),
        assumptions=(
            "Pinned joints, loads only at the joints and two supports at the ends of the bottom chord.",
            "The end points of the top chord carry half a panel load, which goes straight into the support.",
            "A pitched truss has its largest chord forces beside the support; a parallel one at midspan, exact for an even number of panels.",
        ),
        limitations=(
            "A code of permissible stresses: forces are working values, without load factors.",
            "Wind can lift a light roof and turn the forces around: take it as a load case of its own with its real direction, not as a vertical load.",
            "Web forces depend on the layout of the webs and do not come out here.",
            "The heights and spacings are the usual ones of SP 33, not limits of a code.",
        ),
        sources=(
            sp33("6.1.1, 6.1.2, Appendix K, example 4", "Proportions, spacing, camber and analysis of trusses."),
            is2366("5.8.1, Appendix B", "Camber, and a truss of 12 m as an example."),
            is883("7.9", "Members of trusses, also for forces that change sign."),
        ),
        related=(
            "mechanical/J-6604",
            "mechanical/J-6606",
            "mechanical/J-7401",
            "mechanical/J-7403",
        ),
        formula=_formula,
    )
)
