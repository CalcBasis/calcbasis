"""mechanical/R-8610 — Column wrapped with steel wire: volume ratio of stirrups (GB 50367)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._strengthen import (
    SCOPE_STRENGTHEN,
    gb50367,
)

CALC_ID = "mechanical/R-8610"
USE = {"round": 0.75, "square": 0.55, "rectangle": 0.35}


def _formula(v, ctx):
    b, h, radius = v["width"], v["depth"], v["corner_radius"]
    if v["shape"] == "round":
        area, length = math.pi * b**2 / 4.0, math.pi * b
    else:
        if v["shape"] == "square":
            h = b if h is None else h
            if h != b:
                raise CalcError(
                    "invalid_value", f"{CALC_ID}: a square has equal sides.", hint="Set shape to rectangle."
                )
        elif h is None:
            raise CalcError("missing_input", f"{CALC_ID}: a rectangle needs depth.", hint="Give the other side.")
        if max(b, h) > 1.5 * min(b, h) * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the sides differ by more than 1.5 times.",
                hint="Use another method, such as a jacket (mechanical/R-8503).",
            )
        if 2.0 * radius > min(b, h):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: corner_radius is too large for the section.",
                hint="The radius is usually 30 mm or a little more.",
            )
        area = b * h - (4.0 - math.pi) * radius**2
        length = 2.0 * (b + h) - (8.0 - 2.0 * math.pi) * radius
        if radius < 30.0:
            ctx.warn("sharp_corner", "The corners must be rounded to 30 mm at least (14.3.2).")
    wire = math.pi * v["wire_diameter"] ** 2 / 4.0
    if not 5.0 <= v["wire_spacing"] <= 30.0:
        ctx.warn("spacing", "The figure of the code shows a wire spacing of 5 to 30 mm.")
    factor = USE[v["shape"]]
    one = factor * wire * length / area * v["wire_strength"] / v["stirrup_strength"]
    added = one / v["wire_spacing"]
    whole = v["old_ratio"] / 100.0 + added
    result = {
        "ratio": 100.0 * whole,
        "added_ratio": 100.0 * added,
        "confined_area": area,
        "turn_length": length,
        "wire_area": wire,
        "shape_factor": factor,
    }
    if v["needed_ratio"] is not None:
        result["utilization"] = v["needed_ratio"] / whole
        lack = (v["needed_ratio"] - v["old_ratio"]) / 100.0
        if lack > 0.0:
            result["needed_spacing"] = one / lack
        if v["needed_ratio"] > 100.0 * whole * (1.0 + 1e-9):
            ctx.warn("too_little", "The ratio is still too small. Wind the wire closer.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Column wrapped with steel wire: volume ratio of stirrups (GB 50367)",
        version="1.0.0",
        summary="Volume ratio of stirrups that counts for a concrete column after steel wire was wound around it, and the spacing of the wire that a wanted ratio needs, to GB 50367.",
        keywords=(
            "strengthening",
            "wire wrapping",
            "wrapped column",
            "ductility",
            "stirrup ratio",
            "confinement",
            "seismic retrofit",
            "绕丝加固",
            "绕丝法",
            "体积配箍率",
            "位移延性",
            "箍筋加密区",
            "GB 50367",
        ),
        inputs=(
            Param("shape", "Shape of the column.", kind="choice", choices=("round", "square", "rectangle")),
            positive("width", "Side or diameter of the old column.", "mm", "b"),
            positive("depth", "Other side of a rectangle.", "mm", "h", False),
            Param(
                "corner_radius",
                "Radius to which the corners are ground.",
                unit="mm",
                symbol="r",
                default=30.0,
                default_reason="least radius, 14.3.2",
                hard_min=0.0,
            ),
            positive("old_ratio", "Volume ratio of the old stirrups at the end of the column.", "percent", "ρ_ve"),
            Param(
                "stirrup_strength",
                "Design strength of the old stirrups.",
                unit="MPa",
                symbol="f_yv",
                default=210.0,
                default_reason="old plain bars",
                hard_min=100.0,
                hard_max=435.0,
            ),
            Param(
                "wire_diameter",
                "Diameter of the wire.",
                unit="mm",
                symbol="d_w",
                default=4.0,
                default_reason="14.3.1",
                hard_min=3.0,
                hard_max=6.0,
            ),
            positive("wire_spacing", "Spacing of the turns.", "mm", "s_s"),
            Param(
                "wire_strength",
                "Design strength of the wire.",
                unit="MPa",
                symbol="f_ys",
                default=300.0,
                default_reason="14.2.1",
                hard_min=100.0,
                hard_max=300.0,
            ),
            positive(
                "needed_ratio", "Volume ratio that the column needs (mechanical/R-4306).", "percent", "ρ_n", False
            ),
        ),
        outputs=(
            Output("utilization", "Needed ratio against the ratio that counts.", "percent", "η"),
            Output("ratio", "Volume ratio that counts.", "percent", "ρ_v"),
            Output("added_ratio", "Part of the wire.", "percent", "ρ_vs"),
            Output("needed_spacing", "Largest spacing of the wire that is enough.", "mm", "s_n"),
            Output("confined_area", "Concrete inside the wire.", "mm**2", "A_cor"),
            Output("turn_length", "Length of one turn.", "mm", "l_ss"),
            Output("wire_area", "Area of one wire.", "mm**2", "A_ss"),
            Output("shape_factor", "Factor for the shape of the column.", "1", "ψ_vs"),
        ),
        formulas=(
            "ρ_v = ρ_ve + ρ_vs",
            "ρ_vs = ψ_vs·A_ss·l_ss/(s_s·A_cor)·f_ys/f_yv",
            "ψ_vs = 0.75 for a round, 0.55 for a square and 0.35 for a rectangular column",
            "A_cor = b·h − (4 − π)·r², l_ss = 2·(b + h) − (8 − 2·π)·r; round: A_cor = π·b²/4, l_ss = π·b",
            "s_n = ψ_vs·A_ss·l_ss/((ρ_n − ρ_ve)·A_cor)·f_ys/f_yv",
            "η = ρ_n/ρ_v",
        ),
        assumptions=(
            "The length of a turn is taken along the old face. The four extra bars of 25 mm at the corners would make it longer, so this is safe.",
        ),
        limitations=(
            SCOPE_STRENGTHEN,
            "The method makes the column more ductile. It does not raise its strength here.",
            "The old concrete must be from C10 to C50 (14.1.2), and the sides may differ by 1.5 times at most (14.1.3).",
            "The wire is annealed cold-drawn wire of 4 mm on four extra bars of 25 mm, covered with fine concrete or mortar (14.3.1).",
        ),
        sources=(
            gb50367(
                "10.4.3, 14.1.1 to 14.1.4, 14.2.1, 14.3.1, 14.3.2",
                "Volume ratio of stirrups with wound wire, size of the confined concrete and details.",
            ),
        ),
        related=(
            "mechanical/R-8608",
            "mechanical/R-4306",
            "mechanical/R-8505",
            "mechanical/R-8503",
        ),
        formula=_formula,
    )
)
