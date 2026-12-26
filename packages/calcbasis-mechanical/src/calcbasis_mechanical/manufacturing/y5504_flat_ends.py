"""mechanical/Y-5504 — flat ends of a rolled shell and plate length."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import FLAT_ENDS, one_of, scope_error

CALC_ID = "mechanical/Y-5504"


def _formula(v, ctx):
    given = one_of(CALC_ID, v, ("flat_length", "roll_distance"))
    flat = v["flat_length"] if given == "flat_length" else v["roll_distance"] / 2.0
    outer = v["inner_diameter"] / 2.0 + v["thickness"]
    net = math.pi * (v["inner_diameter"] + v["thickness"]) - v["root_gap"]
    if net <= 2.0 * flat:
        raise scope_error(CALC_ID, "the shell is shorter than its two flat ends.", "Take a machine with closer rolls.")
    peak = math.hypot(outer, flat) - outer
    out = {
        "net_length": net,
        "cut_length": net + 2.0 * flat,
        "flat_end": flat,
        "seam_peak": peak,
        "seam_angle": 2.0 * math.degrees(math.atan(flat / outer)),
    }
    if v["allowed_deviation"] is not None:
        allowed = v["allowed_deviation"]
        out["largest_flat"] = math.sqrt(allowed * (2.0 * outer + allowed))
        if peak > allowed * (1.0 + 1e-9):
            ctx.warn("prebend", "The flat ends spoil the shape: bend them first, or cut them off after rolling.")
    if v["shell_length"] is not None:
        out["waste_mass"] = 2.0 * flat * v["thickness"] * v["shell_length"] * v["density"] * 1.0e-9
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flat ends of a rolled shell and plate length",
        version="1.0.0",
        summary="Length of plate for a rolled shell with the allowance for straight ends, the dent at the seam when the ends stay flat, and the largest flat end for a given tolerance of the shape.",
        keywords=(
            "plate rolling",
            "flat ends",
            "straight edge",
            "blank length",
            "pre-bending",
            "peaking",
            "卷板",
            "直边",
            "剩余直边",
            "下料长度",
            "预弯",
        ),
        inputs=(
            Param(
                "inner_diameter",
                "Inside diameter of the shell.",
                unit="mm",
                symbol="D_i",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("thickness", "Thickness of the plate.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "flat_length",
                "Flat length left at each end. Give this or roll_distance.",
                unit="mm",
                symbol="l_f",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "roll_distance",
                "Distance between the centres of the two lower rolls of a symmetrical machine.",
                unit="mm",
                symbol="a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "root_gap",
                "Gap of the weld at the seam.",
                unit="mm",
                symbol="g",
                required=False,
                default=0.0,
                default_reason="no gap",
                hard_min=0.0,
            ),
            Param(
                "allowed_deviation",
                "Largest deviation from the circle allowed at the seam.",
                unit="mm",
                symbol="e_x",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shell_length",
                "Length of the shell, for the mass.",
                unit="mm",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Density of the plate.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=7850.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("net_length", "Plate length without allowance.", "mm", "L_0"),
            Output("cut_length", "Plate length when both flat ends are cut off after rolling.", "mm", "L_c"),
            Output("flat_end", "Flat length at each end.", "mm", "l_f"),
            Output("seam_peak", "How far the seam stands out when the flat ends are left.", "mm", "e_p"),
            Output("seam_angle", "Kink at the seam when the flat ends are left.", "deg", "ψ"),
            Output("largest_flat", "Longest flat end within the deviation allowed.", "mm", "l_x"),
            Output("waste_mass", "Mass of the two ends cut off.", "kg", "m_w"),
        ),
        formulas=(
            "L_0 = π·(D_i + t) − g",
            "l_f = a/2",
            "L_c = L_0 + 2·l_f",
            "e_p = √(R² + l_f²) − R, R = D_i/2 + t",
            "ψ = 2·atan(l_f/R)",
        ),
        assumptions=(
            "The ends stay straight and run off the circle as tangents; the rest is a true circle.",
            "A symmetrical three-roll machine bends only the part that passes under the top roll, so half the distance of the lower rolls stays flat.",
        ),
        limitations=(
            "Four-roll and pinch machines leave a much shorter flat end, often given as a multiple of the thickness by the maker.",
            "Springback and stretching of the plate are not counted.",
        ),
        sources=(FLAT_ENDS,),
        related=(
            "mechanical/Y-5501",
            "mechanical/Y-5502",
            "mechanical/Y-5105",
        ),
        formula=_formula,
    )
)
