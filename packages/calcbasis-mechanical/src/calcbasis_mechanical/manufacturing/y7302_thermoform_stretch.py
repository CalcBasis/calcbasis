"""mechanical/Y-7302 — draw ratio and mean wall of a thermoformed part."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import STRETCH, need, reject_unused, round_area, scope_error

CALC_ID = "mechanical/Y-7302"


FIELDS = {"box": ("length", "width"), "cup": ("rim_diameter", "base_diameter"), "dome": ("rim_diameter",)}


def _formula(v, ctx):
    shape, depth = v["shape"], v["depth"]
    need(CALC_ID, v, FIELDS[shape], f"the shape {shape}")
    others = {name for names in FIELDS.values() for name in names} - set(FIELDS[shape])
    reject_unused(CALC_ID, v, tuple(sorted(others)), f"the shape {shape}")
    if shape == "box":
        opening, small = v["length"] * v["width"], min(v["length"], v["width"])
        surface = opening + 2.0 * depth * (v["length"] + v["width"])
    else:
        small = v["rim_diameter"]
        opening = round_area(small)
        if shape == "cup":
            base = v["base_diameter"]
            if base > small:
                raise scope_error(
                    CALC_ID, "the bottom is wider than the opening.", "The part would not leave its mould."
                )
            slant = math.hypot(depth, 0.5 * (small - base))
            surface = round_area(base) + 0.5 * math.pi * (small + base) * slant
        else:
            surface = opening + math.pi * depth**2
    ratio = surface / opening
    if depth > small:
        ctx.warn("deep_part", "The part is deeper than its opening is wide: a plug or prestretching is usual.")
    return {
        "areal_ratio": ratio,
        "linear_ratio": depth / small,
        "mean_wall": v["sheet_thickness"] / ratio,
        "surface": surface / 100.0,
        "needed_sheet": v["wanted_wall"] * ratio if v["wanted_wall"] else 0.0,
        "thinning": 100.0 * (1.0 - 1.0 / ratio),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Draw ratio and mean wall of a thermoformed part",
        version="1.0.0",
        summary="Areal and linear draw ratio and mean wall thickness of a box, a tapered cup or a dome formed from a clamped sheet, and the sheet thickness for a wanted mean wall.",
        keywords=(
            "thermoforming",
            "draw ratio",
            "areal draw ratio",
            "wall thickness",
            "vacuum forming",
            "拉伸比",
            "热成形",
            "吸塑壁厚",
            "壁厚",
        ),
        inputs=(
            Param("shape", "Shape of the part.", kind="choice", choices=("box", "cup", "dome")),
            Param(
                "sheet_thickness",
                "Thickness of the sheet.",
                unit="mm",
                symbol="t_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("depth", "Depth of the part.", unit="mm", symbol="H", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "length",
                "Length of the opening of a box.",
                unit="mm",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Width of the opening of a box.",
                unit="mm",
                symbol="W",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rim_diameter",
                "Diameter of the opening of a cup or dome.",
                unit="mm",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "base_diameter",
                "Diameter of the bottom of a cup.",
                unit="mm",
                symbol="D_b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wanted_wall",
                "Mean wall wanted.",
                unit="mm",
                symbol="t_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("areal_ratio", "Surface of the part over area of the opening.", "1", "R_A"),
            Output("linear_ratio", "Depth over smallest opening.", "1", "H/D"),
            Output("mean_wall", "Mean wall thickness.", "mm", "t_m"),
            Output("surface", "Surface of the part.", "cm**2", "A"),
            Output("needed_sheet", "Sheet thickness for the wall wanted; zero without one.", "mm", "t_n"),
            Output("thinning", "Mean loss of thickness.", "percent", "r_t"),
        ),
        formulas=(
            "R_A = A/A_0, t_m = t_0/R_A",
            "box: A = L·W + 2·H·(L + W)",
            "cup: A = π/4·D_b² + π/2·(D + D_b)·√(H² + (D − D_b)²/4)",
            "dome: A = π·(D²/4 + H²)",
        ),
        assumptions=(
            "The sheet is clamped at the opening and no plastic flows in from the rim.",
            "The volume stays the same.",
        ),
        limitations=(
            "The wall is not even: the place that touches the mould last, often a corner, is far thinner than the mean.",
            "Fillets are not counted.",
            "The dome is a part of a ball.",
        ),
        sources=(STRETCH,),
        related=(
            "mechanical/Y-7301",
            "mechanical/Y-7304",
        ),
        formula=_formula,
    )
)
