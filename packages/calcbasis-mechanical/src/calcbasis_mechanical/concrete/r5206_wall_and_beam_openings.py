"""mechanical/R-5206 — Extra bars at small openings in walls and coupling beams (JGJ 3)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    jgj3,
)
from ._wall import SCOPE_WALL

CALC_ID = "mechanical/R-5206"


def _formula(v, ctx):
    if v["place"] == "coupling_beam":
        if v["beam_height"] is None or v["hole_height"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: coupling_beam needs beam_height and hole_height.",
                hint="hole_height is the diameter of a round sleeve.",
            )
        h, hole = v["beam_height"], v["hole_height"]
        least = max(h / 3.0, 200.0)
        above = v["depth_above"] if v["depth_above"] is not None else (h - hole) / 2.0
        below = h - hole - above
        if below <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the hole does not fit into the beam.",
                hint="Check beam_height, hole_height and depth_above.",
            )
        if min(above, below) < least * (1.0 - 1e-9):
            ctx.warn(
                "hole_too_large",
                "The concrete above or below the hole is not deep enough. Make the hole smaller, move it or make the beam higher.",
            )
        ctx.warn(
            "check_strength",
            "Check the bending and shear strength of the beam at the hole, and add bars of at least 12 mm and stirrups there.",
        )
        return {
            "least_depth": least,
            "depth_over": above,
            "depth_under": below,
            "utilization": 100.0 * least / min(above, below),
            "largest_hole": max(h - 2.0 * least, 0.0),
        }
    need = ("hole_width", "hole_height", "level_diameter", "level_spacing", "upright_diameter", "upright_spacing")
    missing = [name for name in need if v[name] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a wall also needs {', '.join(missing)}.",
            hint="The mesh of the wall and the size of the opening.",
        )
    if max(v["hole_width"], v["hole_height"]) >= 800.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: this rule is for openings with sides below 800 mm.",
            hint="Larger openings need their own edge members in the wall.",
        )
    bar = math.pi * v["extra_diameter"] ** 2 / 4.0
    if v["extra_diameter"] < 12.0:
        ctx.warn("bars_too_thin", "The extra bars need a diameter of 12 mm or more.")
    result = {}
    for name, size, kind in (("level", v["hole_height"], "level"), ("upright", v["hole_width"], "upright")):
        cut = math.ceil(size / v[f"{kind}_spacing"] * (1.0 - 1e-9))
        area = v["layers"] * cut * math.pi * v[f"{kind}_diameter"] ** 2 / 4.0
        side = max(math.ceil(area / 2.0 / bar * (1.0 - 1e-9)), 2)
        result[f"cut_{name}"] = area
        result[f"{name}_bars"] = float(side)
        if v["anchorage_length"] is not None:
            other = v["hole_width"] if kind == "level" else v["hole_height"]
            result[f"{name}_length"] = other + 2.0 * v["anchorage_length"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Extra bars at small openings in walls and coupling beams (JGJ 3)",
        version="1.0.0",
        summary="Bars that replace the cut bars at a small opening in a shear wall, and the least depth of concrete above and below a hole through a coupling beam, to JGJ 3, 7.2.28.",
        keywords=(
            "opening",
            "small hole",
            "shear wall",
            "coupling beam",
            "extra bars",
            "pipe sleeve",
            "JGJ 3",
            "剪力墙",
            "洞口补强",
            "补强钢筋",
            "连梁开洞",
            "套管",
        ),
        inputs=(
            Param(
                "place",
                "wall: an opening in a shear wall. coupling_beam: a pipe through a coupling beam.",
                kind="choice",
                choices=("wall", "coupling_beam"),
            ),
            positive("hole_width", "Width of the opening.", "mm", "b_w", False),
            positive("hole_height", "Height of the opening, or the diameter of a sleeve.", "mm", "h_w", False),
            positive("level_diameter", "Diameter of the horizontal bars of the wall.", "mm", "d_h", False),
            positive("level_spacing", "Spacing of the horizontal bars.", "mm", "s_v", False),
            positive("upright_diameter", "Diameter of the upright bars of the wall.", "mm", "d_v", False),
            positive("upright_spacing", "Spacing of the upright bars.", "mm", "s_h", False),
            Param(
                "layers",
                "Layers of bars in the wall.",
                whole=True,
                unit="1",
                symbol="n_l",
                hard_min=1,
                default=2,
                default_reason="one layer at each face",
            ),
            Param(
                "extra_diameter",
                "Diameter of the extra bars.",
                unit="mm",
                symbol="d_e",
                default=12.0,
                default_reason="smallest value of the code",
                hard_min=6.0,
                hard_max=40.0,
            ),
            positive(
                "anchorage_length", "Anchorage length of the extra bars, l_aE with an earthquake.", "mm", "l_a", False
            ),
            positive("beam_height", "Height of the coupling beam.", "mm", "h_b", False),
            positive(
                "depth_above",
                "Concrete above the hole in the beam. Left out, the hole is in the middle.",
                "mm",
                "h_1",
                False,
            ),
        ),
        outputs=(
            Output("level_bars", "Horizontal extra bars above the opening, and as many below.", "1", "n_h"),
            Output("upright_bars", "Upright extra bars at each side of the opening.", "1", "n_v"),
            Output("cut_level", "Area of the horizontal bars that the opening cuts.", "mm**2", "A_h"),
            Output("cut_upright", "Area of the upright bars that the opening cuts.", "mm**2", "A_v"),
            Output("level_length", "Length of the horizontal extra bars.", "mm", "l_h"),
            Output("upright_length", "Length of the upright extra bars.", "mm", "l_v"),
            Output("least_depth", "Least concrete above and below a hole in a beam.", "mm", "h_min"),
            Output("depth_over", "Concrete above the hole.", "mm", "h_o"),
            Output("depth_under", "Concrete below the hole.", "mm", "h_u"),
            Output("utilization", "Least concrete over the smaller one of both.", "percent", "η"),
            Output("largest_hole", "Largest hole in the middle of the beam.", "mm", "h_wmax"),
        ),
        formulas=(
            "A_h = n_l·m_h·π·d_h²/4, m_h = h_w/s_v rounded up",
            "A_v = n_l·m_v·π·d_v²/4, m_v = b_w/s_h rounded up",
            "n_h = (A_h/2)/(π·d_e²/4), n_v = (A_v/2)/(π·d_e²/4), rounded up, at least 2",
            "l_h = b_w + 2·l_a, l_v = h_w + 2·l_a",
            "h_min = max(h_b/3, 200 mm)",
            "h_o = h_1 or (h_b − h_w)/2, h_u = h_b − h_w − h_o",
            "η = h_min/min(h_o, h_u), h_wmax = h_b − 2·h_min",
        ),
        assumptions=(
            "The bars at both sides of the opening together replace the cut bars, half at each side.",
            "The largest possible number of bars is cut.",
        ),
        limitations=(
            SCOPE_WALL,
            "For openings with sides below 800 mm that the analysis of the building leaves out.",
            "The least depth of 7.2.28 is meant for the effective depth. Add the cover to be exact.",
            "Extra bars need a diameter of at least 12 mm. Holes at the ends of a coupling beam are worse than holes in the middle.",
        ),
        sources=(jgj3("7.2.28", "Openings in walls and coupling beams."),),
        related=(
            "mechanical/R-5105",
            "mechanical/R-5202",
            "mechanical/R-5203",
        ),
        formula=_formula,
    )
)
