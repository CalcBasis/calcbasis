"""mechanical/T-4101 — roof plates between the rafters of a supported cone roof (API 650, 5.10.4.4)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import CORROSION, OTHER_EDITIONS, api650, positive
from ._roof import MIN_ROOF

CALC_ID = "mechanical/T-4101"
WIDEST = 2100.0  # mm


def _formula(v, ctx):
    left = v["roof_thickness"] - v["corrosion_allowance"]
    if left <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the corrosion allowance uses up the whole plate.",
            hint="roof_thickness is the nominal thickness of the new plate.",
        )
    if v["roof_thickness"] < (MIN_ROOF + v["corrosion_allowance"]) * (1.0 - 1e-9):
        ctx.warn("below_minimum", "Roof plates need at least 5 mm plus the corrosion allowance.")
    ratio = math.sqrt(1.5 * v["yield_strength"] / (v["roof_pressure"] / 1000.0))
    strength = left * ratio
    result = {"strength_spacing": strength, "largest_spacing": min(strength, WIDEST)}
    spacing = v["rafter_spacing"]
    if spacing is not None:
        needed = max(spacing / ratio, MIN_ROOF) + v["corrosion_allowance"]
        result |= {"utilization": 100.0 * spacing / result["largest_spacing"], "required_thickness": needed}
        if spacing > result["largest_spacing"] * (1.0 + 1e-9):
            ctx.warn("rafters_too_far", f"The rafters may be at most {result['largest_spacing']:.4g} mm apart.")
    if v["diameter"] is not None:
        result["rafters"] = float(math.ceil(math.pi * v["diameter"] * 1000.0 / result["largest_spacing"] - 1e-9))
    return result


register(
    Calculation(
        id=CALC_ID,
        name="API 650 rafter spacing of a supported cone roof",
        version="1.0.0",
        summary="Largest distance between the rafters under the roof plates of a supported cone roof by API 650, 5.10.4.4, with the plate thickness for a given distance and the number of rafters at the shell.",
        keywords=(
            "API 650 rafter spacing",
            "supported cone roof plate span",
            "tank roof plate thickness between rafters",
            "number of rafters tank roof",
            "椽子间距",
            "支承式锥顶顶板",
            "罐顶板厚度",
        ),
        inputs=(
            positive(
                "roof_pressure",
                "Uniform roof load: plates, live load or snow, and vacuum, from the load combinations.",
                "kPa",
                "p",
            ),
            positive("roof_thickness", "Nominal thickness of the roof plate.", "mm", "t_h"),
            CORROSION,
            positive("yield_strength", "Minimum yield strength of the roof plate.", "MPa", "F_y"),
            positive(
                "rafter_spacing",
                "Distance of the rafters, centre to centre, measured around the tank.",
                "mm",
                "b",
                required=False,
            ),
            positive("diameter", "Nominal tank diameter, for the number of rafters.", "m", "D", required=False),
        ),
        outputs=(
            Output("largest_spacing", "Largest allowed distance of the rafters.", "mm", "b_max"),
            Output("strength_spacing", "Distance from the strength of the plate alone.", "mm", "b_s"),
            Output("utilization", "Given over largest distance.", "percent", "η"),
            Output("required_thickness", "Nominal plate thickness for the given distance.", "mm", "t_req"),
            Output("rafters", "Smallest number of rafters at the shell.", "1", "n"),
        ),
        formulas=(
            "b_s = t·√(1.5·F_y/p), t = t_h − CA",
            "b_max = min(b_s, 2100 mm), η = b/b_max",
            "t_req = max(b·√(p/(1.5·F_y)), 5 mm) + CA",
            "n = π·D/b_max, rounded up",
        ),
        assumptions=("Lap-welded plates that lie on the rafters and carry the load as long strips over many spans.",),
        limitations=(
            OTHER_EDITIONS,
            "Rafters, girders and columns need their own check for strength and buckling.",
            "Rings of girders let the inner rafters be fewer; the count is for the outer row at the shell.",
        ),
        sources=(
            api650(
                "5.10.2.2 and 5.10.4.4",
                "Largest span of the roof plate between rafters, and the smallest plate thickness.",
            ),
        ),
        related=("mechanical/T-4001", "mechanical/T-5204", "mechanical/G-2101", "mechanical/T-1006"),
        formula=_formula,
    )
)
