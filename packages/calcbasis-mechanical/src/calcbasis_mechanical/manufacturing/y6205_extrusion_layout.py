"""mechanical/Y-6205 — extrusion: press force, length and yield."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import VOLUME_KEPT, round_area, scope_error

CALC_ID = "mechanical/Y-6205"


def _formula(v, ctx):
    bore = round_area(v["container_diameter"])
    if v["billet_diameter"] > v["container_diameter"]:
        raise scope_error(CALC_ID, "the billet does not fit into the container.", "Take a smaller billet.")
    ratio = bore / (v["holes"] * v["section_area"])
    if ratio <= 1.0:
        raise scope_error(CALC_ID, "the extrusions are larger than the container.", "Check section_area and holes.")
    volume = round_area(v["billet_diameter"]) * v["billet_length"]
    upset = volume / bore
    if v["butt_length"] >= upset:
        raise scope_error(CALC_ID, "the butt is as long as the billet.", "Take a longer billet.")
    length = (upset - v["butt_length"]) * ratio
    usable = length - v["end_scrap"]
    if usable <= 0.0:
        raise scope_error(CALC_ID, "the end scrap is as long as the extrusion.", "Take a longer billet.")
    unit = v["density"] * 1.0e-9
    out = {
        "extrusion_ratio": ratio,
        "upset_length": upset,
        "extruded_length": length / 1000.0,
        "billet_mass": volume * unit,
    }
    good = usable
    if v["piece_length"] is not None:
        count = (usable + v["saw_width"]) / (v["piece_length"] + v["saw_width"])
        if count > 1.0e9:
            raise scope_error(CALC_ID, "that is an absurd number of pieces.", "Check piece_length.")
        whole = math.floor(count * (1.0 + 1e-9))
        good = whole * v["piece_length"]
        out["pieces"] = v["holes"] * whole
        if whole == 0:
            ctx.warn("no_piece", "The extrusion is shorter than one piece.")
    mass = v["holes"] * v["section_area"] * good * unit
    out |= {"good_mass": mass, "yield_share": 100.0 * mass / (volume * unit)}
    if v["pressure"] is not None:
        out["needed_force"] = v["pressure"] * bore / 1.0e6
    if v["press_force"] is not None:
        out["press_pressure"] = v["press_force"] * 1.0e6 / bore
        if v["pressure"] is not None:
            out["press_use"] = 100.0 * out["needed_force"] / v["press_force"]
            if out["press_use"] > 100.0 * (1.0 + 1e-9):
                ctx.warn(
                    "press_too_small",
                    "The press cannot reach the pressure: heat the billet, shorten it or use more holes.",
                )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Extrusion: press force, length and yield",
        version="1.0.0",
        summary="Force of the press from the pressure on the billet, length of the extrusion, butt and end scrap, whole pieces per billet and the yield, for one or several holes in the die.",
        keywords=(
            "extrusion press",
            "billet",
            "butt",
            "yield",
            "extruded length",
            "挤压机",
            "压余",
            "成材率",
            "铸锭",
            "挤压长度",
        ),
        inputs=(
            Param(
                "billet_diameter",
                "Diameter of the billet.",
                unit="mm",
                symbol="D_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "billet_length", "Length of the billet.", unit="mm", symbol="L_b", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "container_diameter",
                "Inside diameter of the container.",
                unit="mm",
                symbol="D_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "section_area",
                "Cross-section of one extrusion.",
                unit="mm**2",
                symbol="A",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "holes",
                "Number of holes in the die.",
                symbol="n",
                required=False,
                default=1.0,
                default_reason="one hole",
                hard_min=1.0,
                whole=True,
            ),
            Param("butt_length", "Length of the butt left in the container.", unit="mm", symbol="l_b", hard_min=0.0),
            Param(
                "end_scrap",
                "Length cut off each extrusion for both ends and the grips.",
                unit="mm",
                symbol="l_e",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "piece_length",
                "Length of the pieces to cut.",
                unit="mm",
                symbol="l_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "saw_width",
                "Width of the saw cut.",
                unit="mm",
                symbol="l_s",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "density", "Density of the metal.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "pressure",
                "Pressure on the billet, for example from mechanical/Y-6201.",
                unit="MPa",
                symbol="p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "press_force",
                "Force of the press.",
                unit="MN",
                symbol="F_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("extrusion_ratio", "Area of the container over the area of all extrusions.", "1", "λ"),
            Output("upset_length", "Length of the billet once it fills the container.", "mm", "L_u"),
            Output("extruded_length", "Length of each extrusion.", "m", "l_x"),
            Output("billet_mass", "Mass of the billet.", "kg", "m_b"),
            Output("pieces", "Whole pieces per billet.", "1", "N"),
            Output("good_mass", "Mass of good metal per billet.", "kg", "m_g"),
            Output("yield_share", "Good metal over billet.", "percent", "Y"),
            Output("needed_force", "Force for the pressure.", "MN", "F"),
            Output("press_use", "Force needed over force of the press.", "percent", "u_F"),
            Output("press_pressure", "Pressure that the press can put on the billet.", "MPa", "p_x"),
        ),
        formulas=(
            "λ = π·D_c²/(4·n·A)",
            "L_u = L_b·(D_b/D_c)²",
            "l_x = (L_u − l_b)·λ",
            "N = n·floor((l_x − l_e + l_s)/(l_p + l_s))",
            "F = p·π·D_c²/4",
        ),
        assumptions=("The billet first fills the container without loss; all holes run equally fast.",),
        limitations=(
            "Hollow sections and dies with a pocket keep some metal in the die at the first billet.",
            "Transverse welds between billets add scrap that depends on the die.",
        ),
        sources=(VOLUME_KEPT,),
        related=(
            "mechanical/Y-6201",
            "mechanical/Y-6202",
            "mechanical/Y-6008",
        ),
        formula=_formula,
    )
)
