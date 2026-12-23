"""mechanical/C-4204 — Load transfer from a column to its footing, with dowels (ACI 318-95)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._codes import SCOPE_CODES as SCOPE
from ._codes import YIELD_STRENGTH, aci318, check_range
from ._gb import positive, zero
from .c1412_anchorage_by_code import _aci318 as development

CALC_ID = "mechanical/C-4204"


def _formula(v, ctx):
    column, footing, fy = v["column_concrete"], v["concrete_strength"], v["yield_strength"]
    check_range("aci318_95", column, None, CALC_ID)
    check_range("aci318_95", footing, fy, CALC_ID)
    c1, c2 = v["column_length"], v["column_width"]
    outs = ((v["length"] * 1e3 - c1) / 2.0, (v["width"] * 1e3 - c2) / 2.0)
    if min(outs) < 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the column must not be larger than the footing.",
            hint="width and length are in m, the other sizes in mm unless you give other units.",
        )
    area = c1 * c2
    reach = min(*outs, 2.0 * v["height"])
    gain = min(math.sqrt((c1 + 2.0 * reach) * (c2 + 2.0 * reach) / area), 2.0)
    above = 0.70 * 0.85 * column * area / 1e3
    below = 0.70 * 0.85 * footing * area * gain / 1e3
    bearing = min(above, below)
    rest = max(v["load"] - bearing, 0.0)
    least = 0.005 * area
    needed = max(rest * 1e3 / (0.70 * fy), v["tension"] * 1e3 / (0.90 * fy))
    result = {
        "dowel_area": max(needed, least),
        "minimum_dowel_area": least,
        "excess_load": rest,
        "bearing_capacity": bearing,
        "column_bearing": above,
        "footing_bearing": below,
        "bearing_gain": gain,
        "bearing_utilization": 100.0 * v["load"] / bearing,
    }
    if rest > 0.0:
        ctx.warn("dowels_carry_load", f"The concrete carries {bearing:.4g} kN, so dowels must carry {rest:.4g} kN.")
    size, count = v["dowel_diameter"], v["dowel_count"]
    if (size is None) != (count is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give dowel_diameter and dowel_count together.",
            hint="Leave both out to get the needed area only.",
        )
    if size is not None:
        given = count * math.pi * size**2 / 4.0
        result["provided_area"] = given
        result["dowel_utilization"] = 100.0 * result["dowel_area"] / given
        if given < result["dowel_area"] * (1.0 - 1e-9):
            ctx.warn("too_few_dowels", f"The dowels have {given:.4g} mm², less than {result['dowel_area']:.4g} mm².")
        bar = {"cover": None, "spacing": None, "coating": "none", "position": "bottom", "lap_share": 100.0}
        share = min(rest * 1e3 / (0.70 * fy) / given, 1.0)
        result["dowel_embedment"] = development(bar, size, footing, fy, share)["compression_length"]
        result["dowel_lap"] = development(bar, size, column, fy, 1.0)["compression_lap"]
        room = v["embedment_depth"]
        if room is not None and room < result["dowel_embedment"] * (1.0 - 1e-9):
            ctx.warn(
                "dowels_too_long",
                "The footing is too thin for the straight part of the dowels. Use more and thinner dowels.",
            )
        if v["tension"] > 0.0:
            ctx.warn(
                "tension_anchorage",
                "The lengths are for compression. Dowels in tension need the lengths of mechanical/C-1412.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Load transfer from a column to its footing, with dowels (ACI 318-95)",
        version="1.0.0",
        summary="Bearing at the foot of a column and on top of the footing, dowels for the rest of the load and for tension, smallest dowel area and their length, to ACI 318-95, 15.8.",
        keywords=(
            "dowels",
            "column base bearing",
            "load transfer",
            "starter bars",
            "minimum dowel area",
            "ACI 318",
            "柱脚传力",
            "插筋",
            "局部承压",
            "最小插筋面积",
            "美标插筋",
        ),
        inputs=(
            positive("load", "Compression at the foot of the column, with load factors.", "kN", "N"),
            zero(
                "tension",
                "Tension at the foot of the column from another load case, with load factors.",
                "kN",
                "T_u",
                "the column stays in compression",
            ),
            positive("column_length", "Side of the column along the length of the footing.", "mm", "c_1"),
            positive("column_width", "Side of the column along the width of the footing.", "mm", "c_2"),
            positive("width", "Width of the footing.", "m", "B"),
            positive("length", "Length of the footing.", "m", "L"),
            positive("height", "Height of the footing.", "mm", "h"),
            positive("column_concrete", "Specified cylinder strength of the column concrete.", "MPa", "f_cc"),
            positive("concrete_strength", "Specified cylinder strength of the footing concrete.", "MPa", "f_ck"),
            YIELD_STRENGTH,
            positive(
                "dowel_diameter",
                "Diameter of the dowels.",
                "mm",
                "φ",
                False,
                hard_max=36.0,
                range_reason="dowels may not be larger than No. 11 (15.8.2.3)",
            ),
            positive("dowel_count", "Number of dowels.", "1", "n", False),
            positive(
                "embedment_depth",
                "Height that is free for the straight part of the dowels, above the bottom bars.",
                "mm",
                "l_v",
                False,
            ),
        ),
        outputs=(
            Output("dowel_area", "Dowel area across the joint.", "mm**2", "A_d"),
            Output("minimum_dowel_area", "Smallest dowel area.", "mm**2", "A_dmin"),
            Output("excess_load", "Load above the bearing capacity.", "kN", "N_d"),
            Output("bearing_capacity", "Smaller of the two bearing capacities.", "kN", "N_b"),
            Output("column_bearing", "Capacity of the column concrete.", "kN", "N_b1"),
            Output("footing_bearing", "Capacity of the footing concrete.", "kN", "N_b2"),
            Output("bearing_gain", "Gain from the larger footing, at most 2.", "1", "k_b"),
            Output("bearing_utilization", "Load over the bearing capacity.", "percent", "η_b"),
            Output("provided_area", "Area of the dowels.", "mm**2", "A_n"),
            Output("dowel_utilization", "Needed over given dowel area.", "percent", "η_d"),
            Output("dowel_embedment", "Straight length of the dowels in the footing, in compression.", "mm", "l_dc"),
            Output("dowel_lap", "Lap of the dowels with column bars of the same size, in compression.", "mm", "l_0c"),
        ),
        formulas=(
            "N_b1 = 0.70·0.85·f_cc·c_1·c_2, N_b2 = 0.70·0.85·f_ck·c_1·c_2·k_b",
            "k_b = √(A_2/(c_1·c_2)) ≤ 2, A_2 = (c_1 + 2·r)·(c_2 + 2·r)",
            "r = min((L − c_1)/2, (B − c_2)/2, 2·h)",
            "N_b = min(N_b1, N_b2), N_d = N − N_b, η_b = N/N_b",
            "A_dmin = 0.005·c_1·c_2",
            "A_d = max(N_d/(0.70·f_yk), T_u/(0.90·f_yk), A_dmin)",
            "A_n = n·π·φ²/4, η_d = A_d/A_n",
            "l_dc = max(0.02·φ·f_yk/√f_ck, 0.0003·φ·f_yk) in psi, cut by N_d, ≥ 8 in",
            "l_0c = 0.0005·f_yk·φ in psi, ≥ 12 in",
        ),
        assumptions=(
            "Concrete cast in place, with a centred load.",
            "The dowels carry compression with the factor 0.70 of tied columns.",
            "The footing is not sloped or stepped inside the reach r.",
        ),
        limitations=(
            SCOPE,
            "If the column brings a moment, nearly all its bars usually go on into the footing (15.8.1.3).",
            "A horizontal force needs its own check for shear friction (15.8.1.4).",
            "Walls have another smallest dowel area (15.8.2.2).",
        ),
        sources=(aci318("9.3.2, 10.17, 12.3, 12.16 and 15.8", "Bearing, dowels and their length."),),
        related=(
            "mechanical/C-1409",
            "mechanical/C-1412",
            "mechanical/C-4201",
            "mechanical/C-4205",
        ),
        formula=_formula,
    )
)
