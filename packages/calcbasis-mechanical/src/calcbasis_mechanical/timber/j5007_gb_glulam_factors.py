"""mechanical/J-5007 — volume, depth and curvature factors of glulam (GB/T 50708)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GLU_SCOPE, gb50708, missing

CALC_ID = "mechanical/J-5007"


def _formula(v, ctx):
    size = curve = 1.0
    if v["depth"] > 300.0:
        if v["load_direction"] == "narrow":
            size = (300.0 / v["depth"]) ** (1.0 / 9.0)
        elif v["moment_length"] is None:
            raise missing(CALC_ID, "a beam deeper than 300 mm needs moment_length.", "For a simple beam give the span.")
        else:
            volume = 130.0 / v["width"] * 305.0 / v["depth"] * 6.4 / v["moment_length"]
            size = min(1.0, volume ** (1.0 / v["species_exponent"]))
    if (v["inner_radius"] is None) != (v["lamination"] is None):
        raise missing(CALC_ID, "a curved beam needs both inner_radius and lamination.", "Give both or none.")
    if v["inner_radius"] is not None:
        ratio = v["lamination"] / (1000.0 * v["inner_radius"])
        if ratio >= 1.0 / 125.0:
            ctx.warn("tight_curve", "The radius must be above 125 times the thickness of the laminations.")
        curve = max(1.0 - 2000.0 * ratio**2, 0.0)
    return {
        "size_factor": size,
        "curvature_factor": curve,
        "strength": size * curve * v["bending_strength"],
        "stability_strength": curve * v["bending_strength"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Volume, depth and curvature factors of glulam (GB/T 50708)",
        version="1.0.0",
        summary="Reduces the bending strength of deep glulam beams for their volume or depth and of curved ones for the bending of the laminations.",
        keywords=(
            "volume factor",
            "size factor",
            "curvature factor",
            "体积调整系数",
            "截面高度调整系数",
            "曲率",
            "层板厚度",
            "GB/T 50708",
            "glulam",
            "glued laminated timber",
            "胶合木",
            "木结构",
        ),
        inputs=(
            Param(
                "bending_strength",
                "Design bending strength with the factors for load, life and exposure.",
                unit="MPa",
                symbol="f_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("width", "Width of the section.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param("depth", "Depth of the section.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "load_direction",
                "wide: the load acts at right angles to the wide face of the layers, as in most beams. narrow: along the layers.",
                kind="choice",
                choices=("wide", "narrow"),
                required=False,
                default="wide",
                default_reason="an ordinary beam",
            ),
            Param(
                "moment_length",
                "Distance between the points of zero moment, for a simple beam the span. Needed for a load on the wide faces at depths above 300 mm.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "species_exponent",
                "Coefficient c of the species.",
                symbol="c",
                required=False,
                default=10.0,
                default_reason="the usual value",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inner_radius",
                "Radius of the inner edge of a curved beam.",
                unit="m",
                symbol="R",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lamination",
                "Thickness of the laminations of a curved beam.",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("size_factor", "Factor for the volume or the depth.", "1", "k_v"),
            Output("curvature_factor", "Factor for the curve.", "1", "k_r"),
            Output("strength", "Bending strength with both factors.", "MPa", "f_m,d"),
            Output(
                "stability_strength",
                "Bending strength without the factor for size, for the checks of stability.",
                "MPa",
                "f_m'",
            ),
        ),
        formulas=(
            "k_v = ((130 mm/b)·(305 mm/h)·(6400 mm/L))^(1/c) ≤ 1 (wide, h > 300 mm)",
            "k_v = (300 mm/h)^(1/9) (narrow, h > 300 mm)",
            "k_r = 1 - 2000·(t/R)²",
            "f_m,d = k_v·k_r·f_m, f_m' = k_r·f_m",
        ),
        assumptions=("A single member; the factors for load, life and exposure are already in the strength.",),
        limitations=(
            GLU_SCOPE,
            "The factors belong to visually or machine graded layers. Glulam of ordinary layers has a table of its own by width and depth (Table 4.2.1-5).",
        ),
        sources=(gb50708("4.2.1, 4.2.3, 5.3.1", "Equations 4.2.1, 4.2.3-1 and 4.2.3-2."),),
        related=(
            "mechanical/J-5005",
            "mechanical/J-5002",
            "mechanical/J-6303",
            "mechanical/J-6301",
        ),
        formula=_formula,
    )
)
