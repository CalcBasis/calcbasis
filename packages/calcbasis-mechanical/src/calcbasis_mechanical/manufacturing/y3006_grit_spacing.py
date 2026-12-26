"""mechanical/Y-3006 — grit spacing and chip space of a wheel."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_WHEEL, scope_error

CALC_ID = "mechanical/Y-3006"


def _formula(v, ctx):
    depth = v["depth_of_cut"]
    if depth > 0.1 * v["wheel_diameter"]:
        raise scope_error(CALC_ID, "the depth of cut is too large for a shallow arc.", "Keep it below a tenth of d_s.")
    ratio = v["work_speed"] / 60.0 / v["wheel_speed"]
    length = math.sqrt(depth * v["wheel_diameter"])
    volume = depth * ratio
    thickness = 2.0 * depth * ratio * v["spacing"] / length
    height, gap = max(volume, thickness), v["chip_length_ratio"] * length
    if height > v["protrusion"] * (1.0 + 1e-9) or gap > v["spacing"] * (1.0 + 1e-9):
        ctx.warn(
            "no_room", "The chips do not find enough room: the wheel will load. Space the grits wider or cut less."
        )
    return {
        "contact_length": length,
        "largest_thickness": 1000.0 * thickness,
        "volume_protrusion": 1000.0 * volume,
        "least_protrusion": 1000.0 * height,
        "least_spacing": gap,
        "protrusion_use": 100.0 * height / v["protrusion"],
        "spacing_use": 100.0 * gap / v["spacing"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Grit spacing and chip space of a wheel",
        version="1.0.0",
        summary="Least protrusion and spacing of the grits of a single-layer wheel so that the chips find room, from wheel and work speed, depth of cut and wheel diameter, and how far a given wheel is from both limits.",
        keywords=(
            "grit spacing",
            "grit protrusion",
            "chip space",
            "wheel loading",
            "single layer wheel",
            "磨粒间距",
            "出露高度",
            "容屑空间",
            "砂轮堵塞",
            "电镀砂轮",
        ),
        inputs=(
            Param(
                "wheel_speed", "Speed of the wheel.", unit="m/s", symbol="v_s", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "work_speed", "Speed of the work.", unit="m/min", symbol="v_w", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "depth_of_cut",
                "Depth of cut of the wheel.",
                unit="mm",
                symbol="a_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wheel_diameter",
                "Diameter of the wheel.",
                unit="mm",
                symbol="d_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "spacing",
                "Distance between grits along the circumference.",
                unit="mm",
                symbol="s_g",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "protrusion",
                "Height of the grits above the bond.",
                unit="mm",
                symbol="h_g",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "chip_length_ratio",
                "Length of the real chip over the length of the uncut layer.",
                symbol="λ_c",
                required=False,
                default=1.0,
                default_reason="upper limit, the chip is not shortened",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("contact_length", "Length of the uncut layer.", "mm", "l_c"),
            Output("largest_thickness", "Largest thickness of the uncut layer of one grit.", "um", "h_m"),
            Output("volume_protrusion", "Protrusion needed for the volume of the chips.", "um", "h_v"),
            Output("least_protrusion", "Protrusion needed for volume and thickness.", "um", "h_n"),
            Output("least_spacing", "Spacing needed for the length of the chip.", "mm", "s_n"),
            Output("protrusion_use", "Protrusion needed over protrusion given.", "percent", "u_h"),
            Output("spacing_use", "Spacing needed over spacing given.", "percent", "u_s"),
        ),
        formulas=(
            "l_c = √(a_e·d_s)",
            "h_v = a_e·v_w/v_s",
            "h_m = 2·a_e·(v_w/v_s)·(s_g/l_c)",
            "s_n = λ_c·l_c, h_n = max(h_v, h_m)",
        ),
        assumptions=(
            "All grits stand equally high and equally far apart, as in a wheel with one layer.",
            "The uncut layer is a wedge, so its mean thickness is half of the largest.",
        ),
        limitations=(
            "In a bonded wheel spacing and protrusion scatter and change with dressing.",
            "A chip that curls needs less length and more height.",
        ),
        sources=(NPTEL_WHEEL,),
        related=(
            "mechanical/Y-3003",
            "mechanical/Y-3005",
            "mechanical/Y-3007",
        ),
        formula=_formula,
    )
)
