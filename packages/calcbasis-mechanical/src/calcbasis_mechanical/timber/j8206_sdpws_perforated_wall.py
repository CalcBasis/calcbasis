"""mechanical/J-8206 — wood shear wall with openings, perforated method (SDPWS)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import SDPWS_LOAD, SDPWS_METHOD, SDPWS_NOMINAL, SDPWS_SCOPE, missing, scope_error, sdpws2027, sdpws_factor

CALC_ID = "mechanical/J-8206"


def _counted(height: float, length: float) -> float:
    """Length of one part that counts, 4.3.3.4."""
    ratio = height / length
    if ratio > 3.5 * (1.0 + 1e-9):
        return 0.0
    return length if ratio <= 2.0 * (1.0 + 1e-9) else 2.0 * length**2 / height


def _formula(v, ctx):
    height, long = v["height"], v["wall_length"]
    if height > 6.096 * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "a perforated shear wall may not be higher than 20 ft.", "Use another method.")
    if v["nominal_shear"] > 35.5362 * (1.0 + 1e-4):
        raise scope_error(
            CALC_ID,
            "the nominal value may not pass 2435 lb/ft for this method.",
            "Use separate walls or force transfer.",
        )
    parts = [(v["segments"], v["segment_length"])]
    if v["other_segments"] > 0:
        if v["other_length"] is None:
            raise missing(CALC_ID, "other_segments needs other_length.", "Give the length of these parts.")
        parts.append((v["other_segments"], v["other_length"]))
    full = sum(count * length for count, length in parts)
    if full > long * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "the parts are longer than the wall.", "Check the lengths.")
    if v["opening_area"] > height * (long - full) * (1.0 + 1e-9) + 1e-9:
        raise scope_error(CALC_ID, "the openings do not fit beside the parts.", "Check opening_area.")
    counted = sum(count * _counted(height, length) for count, length in parts)
    if counted <= 0.0:
        raise scope_error(CALC_ID, "every part has h/b above 3.5.", "Use longer parts.")
    area = height * long
    factor = min(1.0, area / (3.0 * v["opening_area"] + height * full))
    strength = v["nominal_shear"] * sdpws_factor(v["load"], v["method"]) * factor * counted
    if v["force"] > strength * (1.0 + 1e-9):
        ctx.warn("overloaded", "The force is larger than the shear strength.")
    return {
        "utilization": v["force"] / strength,
        "design_shear": strength,
        "opening_factor": factor,
        "effective_length": counted,
        "full_height_share": full / long,
        "opening_share": v["opening_area"] / area,
        "largest_unit_shear": v["force"] / (factor * counted),
        "end_force": v["force"] * height / (factor * counted),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Wood shear wall with openings, perforated method (SDPWS)",
        version="1.0.0",
        summary="Shear strength of a wood-frame shear wall with doors and windows that is tied down only at its two ends, with the opening factor, the length of narrow segments, the largest unit shear and the end forces.",
        keywords=(
            "perforated shear wall",
            "opening",
            "window",
            "door",
            "shear capacity adjustment factor",
            "Co",
            "hold-down",
            "full-height sheathing",
            "开洞剪力墙",
            "穿孔剪力墙",
            "门窗",
            "抗拔",
            "洞口折减",
            "SDPWS",
            "SDPWS 2027",
            "AWC",
            "ASD",
            "LRFD",
            "wood",
            "timber",
            "美国木结构",
        ),
        inputs=(
            SDPWS_LOAD,
            SDPWS_METHOD,
            SDPWS_NOMINAL,
            Param("height", "Height of the wall.", unit="m", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "wall_length",
                "Length of the whole wall with its openings.",
                unit="m",
                symbol="L_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "opening_area",
                "Area of all openings, clear height times width.",
                unit="m**2",
                symbol="A_o",
                hard_min=0.0,
            ),
            Param(
                "segments",
                "Number of full-height parts with the length segment_length. One part stands at each end of the wall.",
                symbol="n_1",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "segment_length",
                "Length of one of these parts.",
                unit="m",
                symbol="b_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "other_segments",
                "Number of full-height parts of another length.",
                symbol="n_2",
                required=False,
                default=0,
                default_reason="all parts are equal",
                hard_min=0.0,
                whole=True,
            ),
            Param(
                "other_length",
                "Length of one of the other parts.",
                unit="m",
                symbol="b_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "force",
                "Shear force on the wall.",
                unit="kN",
                symbol="V",
                required=False,
                default=0.0,
                default_reason="capacity only",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1. 0 without a force.", "1", "U"),
            Output("design_shear", "Shear strength of the wall.", "kN", "V_r"),
            Output("opening_factor", "Factor for the openings.", "1", "C_o"),
            Output("effective_length", "Sum of the lengths of the parts, less for narrow ones.", "m", "Σb_i"),
            Output("full_height_share", "Full-height sheathing over the area of the wall.", "1", "A_fhs/A_w"),
            Output("opening_share", "Openings over the area of the wall.", "1", "A_o/A_w"),
            Output(
                "largest_unit_shear",
                "Largest unit shear. It also acts as an even uplift on the bottom plate.",
                "kN/m",
                "ν_max",
            ),
            Output("end_force", "Tension and compression at the ends of the wall, before dead load.", "kN", "T"),
        ),
        formulas=(
            "ν_r = ν_n'/2.8 (seismic, ASD), 0.5·ν_n' (seismic, LRFD), ν_n'/2 (wind, ASD), 0.8·ν_n' (wind, LRFD)",
            "V_r = ν_r·C_o·Σb_i",
            "C_o = A_w/(3·A_o + A_fhs) ≤ 1, A_w = h·L_w, A_fhs = h·(n1·b1 + n2·b2)",
            "Σb_i = Σ n·b·k, k = 1 for h/b ≤ 2, 2·b/h up to 3.5, 0 above",
            "ν_max = V/(C_o·Σb_i), T = V·h/(C_o·Σb_i)",
        ),
        assumptions=(
            "Blocked wood structural panels on one or both faces, also above and below the openings.",
            "A full-height part stands at each end, and a collector runs over the whole wall.",
            "The top and the bottom of the wall are level.",
        ),
        limitations=(
            SDPWS_SCOPE,
            "The nominal value is not in this calculation. Read it from Table 4.3A with its factor for the framing wood, or take unit values of both faces together from J-8204 with a wall of h/b up to 2.",
            "Sheathed areas with weaker nailing count as openings.",
            "Dead load that holds the ends down is not taken off the end force.",
            "Straps around openings (force transfer) are another method and are not covered.",
        ),
        sources=(
            sdpws2027(
                "4.1.4, 4.3.2.3, 4.3.3.4, 4.3.5.6, 4.3.6.4",
                "Perforated shear walls: limits, opening factor, unit shear and end forces.",
            ),
        ),
        related=(
            "mechanical/J-8204",
            "mechanical/J-8205",
            "mechanical/J-8207",
        ),
        formula=_formula,
    )
)
