"""mechanical/J-3301 — reinforced block masonry in axial compression (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GROUTED_STRENGTH, SCOPE, gb50003

CALC_ID = "mechanical/J-3301"


def _formula(v, ctx):
    area = v["width"] * v["thickness"]
    slender = 1000.0 * v["height"] / v["thickness"]
    factor = 1.0 / (1.0 + 0.001 * slender**2)
    bars = 0.8 * v["bar_strength"] * v["bar_area"] / 1000.0 if v["ties"] == "yes" else 0.0
    masonry = v["strength"] * area / 1000.0
    out = {
        "capacity": factor * (masonry + bars),
        "utilization": v["force"] / (factor * (masonry + bars)),
        "stability_factor": factor,
        "slenderness": slender,
        "area": area / 1e6,
        "bar_share": bars / (masonry + bars),
    }
    if out["utilization"] > 1.0:
        ctx.warn("overloaded", "The force is above the capacity.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Reinforced block masonry in axial compression (GB 50003)",
        version="1.0.0",
        summary="Axial load of a wall or column of grouted concrete blocks with vertical bars.",
        keywords=(
            "reinforced block masonry",
            "grouted block wall",
            "axial compression",
            "concrete block column",
            "配筋砌块砌体",
            "轴心受压",
            "灌孔砌体",
            "芯柱",
            "砌体结构",
            "GB 50003",
        ),
        inputs=(
            Param("force", "Design axial force.", unit="kN", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "width",
                "Length of the wall or longer side of the column.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "thickness",
                "Thickness of the wall or shorter side of the column.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "height",
                "Effective height. The height of the storey may be used.",
                unit="m",
                symbol="H_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            GROUTED_STRENGTH,
            Param("bar_area", "Area of all vertical bars.", unit="mm**2", symbol="A_s", hard_min=0.0),
            Param(
                "bar_strength",
                "Design compressive strength of the bars.",
                unit="MPa",
                symbol="f_y'",
                required=False,
                default=360.0,
                default_reason="HRB400 bars",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ties",
                "yes: ties or horizontal bars hold the vertical bars. no: the vertical bars do not count.",
                kind="choice",
                choices=("yes", "no"),
                required=False,
                default="yes",
                default_reason="usual in reinforced block walls",
            ),
        ),
        outputs=(
            Output("capacity", "Force that the member carries.", "kN", "N_u"),
            Output("utilization", "Force over the capacity.", "1", "u"),
            Output("stability_factor", "Factor for the slenderness.", "1", "φ_0g"),
            Output("slenderness", "Height over thickness.", "1", "β"),
            Output("area", "Area of the section.", "m**2", "A"),
            Output("bar_share", "Part of the capacity that comes from the bars.", "1", "r_s"),
        ),
        formulas=(
            "N ≤ N_u = φ_0g·(f_g·A + 0.8·f_y'·A_s)",
            "φ_0g = 1/(1 + 0.001·β²), β = H_0/h",
            "A_s = 0 without ties",
        ),
        assumptions=(
            "The load acts in the axis.",
            "The strength holds for the gross section with its grouted cavities.",
        ),
        limitations=(
            SCOPE,
            "Least bars and other details (GB 50003, 9.4) are not checked.",
            "A load beside the axis across the thickness is checked as plain masonry with f_g (mechanical/J-2001).",
            "Not a check for earthquakes.",
        ),
        sources=(gb50003("9.2.2, 9.2.3", "Eq. 9.2.2-1 and 9.2.2-2."),),
        related=(
            "mechanical/J-1003",
            "mechanical/J-2001",
            "mechanical/J-3302",
            "mechanical/J-3304",
        ),
        formula=_formula,
    )
)
