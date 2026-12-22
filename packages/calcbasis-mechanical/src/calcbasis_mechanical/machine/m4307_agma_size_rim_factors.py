"""mechanical/M-4307 — AGMA size factor and rim thickness factor."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._agma import INCH, SHIGLEY
from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-4307"


def _formula(v, ctx):
    module, width = v["module"], v["face_width"]
    raw = 1.192 * (width / INCH * math.sqrt(v["form_factor"]) * module / INCH) ** 0.0535
    size = max(1.0, raw)
    out = {"size_factor": size, "raw_size_factor": raw}
    depth = v["whole_depth"] if v["whole_depth"] is not None else 2.25 * module
    rim = 1.0
    if v["rim_thickness"] is not None:
        backup = v["rim_thickness"] / depth
        if backup < 1.2:
            rim = 1.6 * math.log(2.242 / backup)
            ctx.warn(
                "thin_rim",
                f"The rim is only {backup:.3g} times as thick as the teeth are deep. Below 1.2 it bends with the teeth and may crack.",
            )
        out["backup_ratio"] = backup
    out |= {"rim_factor": rim, "least_rim": 1.2 * depth, "combined_factor": size * rim}
    return out


register(
    Calculation(
        id=CALC_ID,
        name="AGMA size and rim thickness factors",
        version="1.0.0",
        summary="Size factor K_s from the face width, module and form factor, and rim thickness factor K_B of a gear with a thin rim, with "
        "the least rim that needs no factor.",
        keywords=(
            "size factor Ks gear",
            "rim thickness factor KB",
            "backup ratio",
            "thin rim gear",
            "gear rim thickness",
            "AGMA size factor",
            "轮缘厚度系数",
            "齿轮尺寸系数",
            "薄轮缘齿轮",
            "轮缘厚度",
        ),
        inputs=(
            positive("module", "Module (transverse module of helical gears).", "mm", "m"),
            positive("face_width", "Face width.", "mm", "F"),
            Param(
                "form_factor",
                "Lewis form factor of the gear, about 0.25 for 13 and 0.48 for 400 teeth.",
                symbol="Y",
                hard_min=0.1,
                hard_max=1.0,
            ),
            optional(
                "rim_thickness", "Thickness of the rim below the teeth. Left out, the rim counts as thick.", "mm", "t_R"
            ),
            optional("whole_depth", "Whole depth of the teeth. Left out, 2.25 modules.", "mm", "h_t"),
        ),
        outputs=(
            Output("size_factor", "Size factor.", "1", "K_s"),
            Output("rim_factor", "Rim thickness factor.", "1", "K_B"),
            Output("combined_factor", "Product of both, for the bending stress.", "1", "K_sB"),
            Output("backup_ratio", "Rim thickness over the depth of the teeth.", "1", "m_B"),
            Output("least_rim", "Least rim thickness without a factor.", "mm", "t_R,min"),
            Output("raw_size_factor", "Size factor before it is limited to 1.", "1", "K_s0", intermediate=True),
        ),
        formulas=(
            "K_s0 = 1.192·(F·m·√Y/25.4²)^0.0535, K_s = max(1, K_s0), F and m in mm",
            "m_B = t_R/h_t, h_t = 2.25·m",
            "m_B < 1.2: K_B = 1.6·ln(2.242/m_B), else K_B = 1",
            "t_R,min = 1.2·h_t, K_sB = K_s·K_B",
        ),
        assumptions=("The rim is as thick over the whole width; spokes and a hub near the teeth are left out.",),
        limitations=(
            "AGMA lets the size factor be 1 for most gears; the equation is the estimate of the textbook.",
            "The rim factor enters the bending stress only, not the contact stress.",
        ),
        sources=(SHIGLEY,),
        related=("mechanical/M-4202", "mechanical/M-4306", "mechanical/M-4309"),
        formula=_formula,
    )
)
