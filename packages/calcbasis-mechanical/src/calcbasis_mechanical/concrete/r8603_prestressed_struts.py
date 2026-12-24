"""mechanical/R-8603 — Column strengthened with prestressed steel struts (GB 50367)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._concrete import stability
from ..foundations._gb import not_negative, positive
from ._beam import (
    gb50010,
)
from ._strengthen import (
    OLD_CONCRETE,
    OLD_STEEL,
    SCOPE_STRENGTHEN,
    SPARE,
    gb50367,
)

CALC_ID = "mechanical/R-8603"


def _formula(v, ctx):
    b, h = v["width"], v["height"]
    slender = 1000.0 * v["buckling_length"] / min(b, h)
    factor = stability(slender)
    if factor is None:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the slenderness {slender:.3g} is above 50.",
            hint="Shorten the free length of the column.",
        )
    inner = v["old_concrete_strength"] * b * h + v["old_steel_strength"] * v["bars"]
    before = 0.9 * factor * inner / 1e3
    strut = v["strut_strength"]
    lack = max(v["force"] - before, 0.0)
    needed = max(1e3 * lack / (0.9 * factor * strut), 1e3 * lack / (0.9 * factor * 0.75 * strut))
    strength = before + 0.9 * factor * 0.75 * strut * v["struts"] / 1e3
    most = v["strut_stability"] * 0.75 * strut
    stress = v["preload"] if v["preload"] is not None else most
    length = 1000.0 * v["strut_length"]
    result = {
        "utilization": 100.0 * v["force"] / strength,
        "strength": strength,
        "old_strength": before,
        "strut_force": lack,
        "needed_area": needed,
        "largest_preload": most,
        "used_preload": stress,
        "stability_factor": factor,
    }
    if v["method"] == "jacking":
        result["jacking"] = length * stress / (0.9 * v["strut_modulus"]) + v["end_gap"]
    else:
        result["side_pull"] = length / 2.0 * math.sqrt(2.2 * stress / v["strut_modulus"]) + v["side_allowance"]
    if v["force"] > strength * (1.0 + 1e-9):
        ctx.warn("too_weak", "The strengthened column is still too weak. Take larger struts.")
    if stress > most * (1.0 + 1e-9):
        ctx.warn("preload_too_high", "The preload is above what the struts may get. They could buckle during the work.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Column strengthened with prestressed steel struts (GB 50367)",
        version="1.0.0",
        summary="Strength of a concrete column under a central force with preloaded steel struts on two sides, the area the struts need, the largest preload, and the amount of jacking or of sideways pull that gives this preload, to GB 50367.",
        keywords=(
            "strengthening",
            "prestressed steel struts",
            "external struts",
            "steel angles",
            "column",
            "axial strength",
            "jacking",
            "预应力撑杆",
            "撑杆加固柱",
            "横向张拉量",
            "顶升量",
            "轴心受压",
            "GB 50367",
        ),
        inputs=(
            positive("force", "Design axial force after the work.", "kN", "N"),
            positive("width", "Width of the column.", "mm", "b"),
            positive("height", "Height of the column section.", "mm", "h"),
            positive("buckling_length", "Buckling length of the column.", "m", "l_0"),
            OLD_CONCRETE,
            positive("bars", "All old bars along the column.", "mm**2", "A_s0"),
            OLD_STEEL,
            positive("struts", "Area of all struts on both sides, four angles or two channels.", "mm**2", "A_p"),
            Param(
                "strut_strength",
                "Design strength of the struts.",
                unit="MPa",
                symbol="f_py",
                default=215.0,
                default_reason="Q235 up to 16 mm",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "strut_modulus",
                "Modulus of the struts.",
                unit="MPa",
                symbol="E_a",
                default=206000.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "strut_stability",
                "Stability factor of one side as a laced strut during the work, with half its length for the sideways pull and its full length for jacking.",
                unit="1",
                symbol="φ_1",
                default=0.9,
                default_reason="a guess for the first run, check it",
                hard_min=0.1,
                hard_max=1.0,
            ),
            positive("strut_length", "Full length of the struts.", "m", "L"),
            Param(
                "method",
                "side_pull: the struts are bent out in the middle and pulled straight. jacking: they are pushed up with jacks or wedges.",
                kind="choice",
                choices=("side_pull", "jacking"),
                default="side_pull",
                default_reason="usual for columns in a building",
            ),
            not_negative("preload", "Wanted stress in the struts. Left out: the largest one.", "MPa", "σ_p", False),
            Param(
                "end_gap",
                "Compression between the end plate and the concrete, 2 to 4 mm, for jacking.",
                unit="mm",
                symbol="a_1",
                default=3.0,
                default_reason="middle of the range",
                hard_min=2.0,
                hard_max=4.0,
            ),
            Param(
                "side_allowance",
                "Allowance for all errors, 5 to 7 mm, for the sideways pull.",
                unit="mm",
                symbol="a_2",
                default=6.0,
                default_reason="middle of the range",
                hard_min=5.0,
                hard_max=7.0,
            ),
        ),
        outputs=(
            Output("utilization", "Force against the strength.", "percent", "η"),
            Output("strength", "Strength of the strengthened column.", "kN", "N_u"),
            Output("old_strength", "Strength before the work.", "kN", "N_0"),
            Output("strut_force", "Force that the struts must take.", "kN", "N_1"),
            Output("needed_area", "Area of struts that is needed.", "mm**2", "A_n"),
            Output("largest_preload", "Largest stress that the struts may get during the work.", "MPa", "σ_max"),
            Output("used_preload", "Stress for which the movement is found.", "MPa", "σ_u"),
            Output("jacking", "Movement of the jacks.", "mm", "Δ L"),
            Output("side_pull", "Sideways pull at the middle.", "mm", "Δ H"),
            Output("stability_factor", "Stability factor of the column.", "1", "φ"),
        ),
        formulas=(
            "N_0 = 0.9·φ·(f_c0·b·h + f_y0·A_s0), N_1 = N − N_0",
            "A_n = max(N_1/(φ·0.9·f_py), N_1/(0.9·φ·0.75·f_py))",
            "N_u = 0.9·φ·(f_c0·b·h + f_y0·A_s0 + 0.75·f_py·A_p)",
            "σ_max = φ_1·0.75·f_py, σ_u = σ_p or σ_max",
            "Δ L = L·σ_u/(0.9·E_a) + a_1",
            "Δ H = L/2·√(2.2·σ_u/E_a) + a_2",
        ),
        assumptions=(
            "The struts bear on the beams or slabs above and below through angles or plates that can carry their force.",
            "The two sides have the same struts.",
        ),
        limitations=(
            SCOPE_STRENGTHEN,
            SPARE,
            "Only a central force. For a column with a moment see 7.4.2 and 7.4.3 of the code.",
            "The battens and the single angles must not buckle. Check them as steel struts.",
            "Bend the struts 3 to 5 mm more than ΔH, but pull them in by ΔH only.",
            "The factor for the stability of the struts is yours to find, for example with mechanical/G-2302.",
            "The old concrete should be C20 at least (7.1.3).",
        ),
        sources=(
            gb50367("7.1.1 to 7.1.3, 7.4.1", "Columns with prestressed struts on two sides."),
            gb50010("Table 6.2.15", "Stability factor."),
        ),
        related=(
            "mechanical/R-8505",
            "mechanical/R-8503",
            "mechanical/R-8608",
            "mechanical/G-2302",
        ),
        formula=_formula,
    )
)
