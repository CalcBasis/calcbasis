"""mechanical/J-3506 — least reinforcement of tie-columns and tie-beams (IS 17848)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import is17848

CALC_ID = "mechanical/J-3506"


def _formula(v, ctx):
    h, t, s = v["depth"], v["thickness"], v["tie_spacing"]
    area = v["bars"] * math.pi * v["bar_diameter"] ** 2 / 4.0
    ties = v["legs"] * math.pi * v["tie_diameter"] ** 2 / 4.0
    least = (0.006 if v["storeys"] <= 2 else 0.008) * h * t
    ties_least = 0.00125 * s * h
    widest = min(200.0, 1.5 * t)
    use = max(least / area, ties_least / ties, s / widest)
    if v["bars"] < 4 or v["bar_diameter"] < 10.0 or v["tie_diameter"] < 6.0:
        ctx.warn("thin_bars", "The code asks for at least four bars of 10 mm and ties of 6 mm (9.1.2, 9.1.3).")
        use = max(use, 4.0 / v["bars"], 10.0 / v["bar_diameter"], 6.0 / v["tie_diameter"])
    if use > 1.0 + 1e-9:
        ctx.warn("too_little_steel", "The bars or ties are below the least amount of the code.")
    out = {
        "utilization": use,
        "bar_area": area,
        "least_bar_area": least,
        "tie_area": ties,
        "least_tie_area": ties_least,
        "largest_spacing": widest,
    }
    if v["zone"] in ("IV", "V"):
        out["end_spacing"] = s / 2.0
        if v["clear_height"] is not None:
            out["end_length"] = max(2.0 * h, 2.0 * t, 1000.0 * v["clear_height"] / 6.0)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Least reinforcement of tie-columns and tie-beams (IS 17848)",
        version="1.0.0",
        summary="Upright bars, ties and their spacing in the concrete members that confine a masonry wall, with the closer ties at the column ends in zones IV and V.",
        keywords=(
            "confined masonry",
            "tie-column",
            "tie-beam",
            "minimum reinforcement",
            "stirrup spacing",
            "约束砌体",
            "构造柱配筋",
            "圈梁",
            "箍筋间距",
            "IS 17848",
            "Indian Standard",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param(
                "depth",
                "Size of the member in the plane of the wall.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "thickness",
                "Size of the member across the wall.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("storeys", "Number of storeys.", symbol="n", hard_min=1.0, whole=True),
            Param("bars", "Number of longitudinal bars.", symbol="n_b", hard_min=1.0, whole=True),
            Param(
                "bar_diameter", "Diameter of the bars.", unit="mm", symbol="d_b", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "tie_diameter", "Diameter of the ties.", unit="mm", symbol="d_t", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "legs",
                "Legs of a tie that cross the shear crack.",
                symbol="n_l",
                required=False,
                default=2.0,
                default_reason="closed ties",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "tie_spacing",
                "Spacing of the ties along the member.",
                unit="mm",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("zone", "Seismic zone.", kind="choice", choices=("II", "III", "IV", "V")),
            Param(
                "clear_height",
                "Clear height of the tie-column in the storey.",
                unit="m",
                symbol="h_o",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("bar_area", "Area of the longitudinal bars.", "mm**2", "A_s"),
            Output("least_bar_area", "Least area of the longitudinal bars.", "mm**2", "A_smin"),
            Output("tie_area", "Area of the tie legs.", "mm**2", "A_t"),
            Output("least_tie_area", "Least area of the tie legs at this spacing.", "mm**2", "A_tmin"),
            Output("largest_spacing", "Largest spacing of the ties.", "mm", "s_max"),
            Output("end_spacing", "Spacing of the ties at the column ends in zones IV and V.", "mm", "s_e"),
            Output("end_length", "Length of the column ends with closer ties.", "mm", "l_e"),
        ),
        formulas=(
            "A_smin = 0.008·h·t, 0.006·h·t up to two storeys",
            "A_tmin = 0.00125·s·h",
            "s_max = min(200 mm, 1.5·t)",
            "s_e = s/2 over l_e = max(2·h, 2·t, h_o/6)",
        ),
        assumptions=(
            "The bars must also carry the forces of the strut-and-tie model; this is only the least amount.",
            "Ties with hooks of 135°.",
        ),
        limitations=(
            "Follows IS 17848:2022. The code was read in a scanned public copy with machine-read text; compare with the print before you build.",
            "The code states the end length as an upper bound of the zone with closer ties; the same length is common as a minimum elsewhere.",
        ),
        sources=(is17848("7.3.11, 8.3.2, 9.1", "Least bars and ties, their spacing and sizes."),),
        related=(
            "mechanical/J-3501",
            "mechanical/J-3507",
            "mechanical/J-3206",
        ),
        formula=_formula,
    )
)
