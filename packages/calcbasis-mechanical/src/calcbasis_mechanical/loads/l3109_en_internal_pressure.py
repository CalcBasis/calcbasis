"""mechanical/L-3109 — internal pressure coefficient c_pi, EN 1991-1-4 7.2.9."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en_wind import en1991_1_4, interpolate, need

CALC_ID = "mechanical/L-3109"
LOW = ((0.33, 0.35), (0.90, -0.30))  # Figure 7.13, h/d ≤ 0.25
HIGH = ((0.33, 0.35), (0.95, -0.50))  # Figure 7.13, h/d ≥ 1.0


def distributed(mu: float, ratio: float) -> float:
    low, high = interpolate(LOW, mu), interpolate(HIGH, mu)
    return low + (high - low) * min(max((ratio - 0.25) / 0.75, 0.0), 1.0)


def _formula(v, ctx):
    case = v["case"]
    out = {}
    if case == "dominant":
        need(v, CALC_ID, ("opening_area_ratio", "cpe_opening"), "a dominant face")
        ratio = v["opening_area_ratio"]
        if ratio < 2.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: a face is dominant only when its openings are at least twice those of the other faces.",
                hint="Use case distributed with the opening ratio μ.",
            )
        out["dominant_factor"] = 0.75 + 0.15 * min(ratio - 2.0, 1.0)
        out["cpi"] = out["dominant_factor"] * v["cpe_opening"]
    elif case == "distributed":
        need(v, CALC_ID, ("opening_ratio", "height_depth_ratio"), "distributed openings")
        if v["opening_ratio"] < 0.33:
            ctx.warn("below_figure", "μ is below 0.33 where Figure 7.13 starts; its first value 0.35 was used.")
        out["cpi"] = distributed(v["opening_ratio"], v["height_depth_ratio"])
    elif case == "unknown":
        out.update({"cpi": 0.2, "cpi_alternative": -0.3})
        ctx.warn("two_cases", "Check both +0.2 and −0.3 and use the more onerous one.")
    else:
        out["cpi"] = -0.60 if case == "open_silo_or_chimney" else -0.40
    if v["velocity_pressure"] is not None:
        out["internal_pressure"] = v["velocity_pressure"] * out["cpi"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Internal pressure coefficient c_pi (EN 1991-1-4)",
        version="1.0.0",
        summary=(
            "Internal pressure coefficient of EN 1991-1-4 7.2.9: a fraction 0.75 to 0.90 of the external coefficient "
            "for a building with a dominant face, Figure 7.13 by opening ratio μ and h/d for distributed openings, "
            "+0.2 and −0.3 when μ cannot be estimated, and the values for open silos, chimneys and vented tanks."
        ),
        keywords=(
            "EN 1991-1-4",
            "internal pressure coefficient",
            "cpi",
            "dominant opening",
            "opening ratio",
            "欧标内压系数",
            "主导洞口",
            "开孔率",
        ),  # fmt: skip
        inputs=(
            Param(
                "case",
                "dominant, distributed, unknown (μ not estimated), open_silo_or_chimney or vented_tank.",
                kind="choice",
                choices=("dominant", "distributed", "unknown", "open_silo_or_chimney", "vented_tank"),
            ),  # fmt: skip
            Param(
                "opening_area_ratio",
                "Openings in the dominant face divided by the openings and leakage of all other faces.",
                symbol="R_A",
                hard_min=0.0,
                required=False,
            ),  # fmt: skip
            Param(
                "cpe_opening",
                "External pressure coefficient at the openings of the dominant face (area-weighted).",
                symbol="c_pe",
                required=False,
            ),  # fmt: skip
            Param(
                "opening_ratio",
                "Area of openings where c_pe is negative or zero, divided by the area of all openings.",
                symbol="μ",
                hard_min=0.0,
                hard_max=1.0,
                required=False,
            ),  # fmt: skip
            Param(
                "height_depth_ratio",
                "Height over depth of the building in the wind direction.",
                symbol="h/d",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),  # fmt: skip
            Param(
                "velocity_pressure",
                "Peak velocity pressure at the internal reference height, for the pressure.",
                unit="kN/m^2",
                symbol="q_p",
                hard_min=0.0,
                required=False,
            ),  # fmt: skip
        ),
        outputs=(
            Output("cpi", "Internal pressure coefficient.", "1", "c_pi"),
            Output("cpi_alternative", "Second value to check when μ is unknown.", "1", "c_pi,2"),
            Output("internal_pressure", "Internal wind pressure for c_pi.", "kN/m^2", "w_i"),
            Output("dominant_factor", "Fraction of c_pe for a dominant face.", "1", "k_d", intermediate=True),
        ),
        formulas=(
            "dominant face: c_pi = 0.75 c_pe at R_A = 2, 0.90 c_pe from R_A = 3, linear between",
            "distributed: c_pi from 0.35 at μ = 0.33 to −0.3 at μ = 0.9 (h/d ≤ 0.25) or −0.5 at 0.95 (h/d ≥ 1)",
            "w_i = q_p c_pi",
        ),
        assumptions=("Between h/d = 0.25 and 1.0 the two lines of Figure 7.13 are interpolated linearly.",),
        limitations=(
            "Not for buildings where two or more sides are more than 30 % open; use the rules for canopy roofs and "
            "free-standing walls.",
            "A door or window that would be dominant when open but is assumed shut in storms needs an accidental "
            "design situation (7.2.9(3)).",
        ),
        sources=(
            en1991_1_4(
                "7.2.9, expressions (7.1) to (7.5), Figure 7.13",
                "Dominant face 0.75 and 0.90; end points of the two lines read from Figure 7.13; +0.2 and −0.3 from "
                "Note 2; −0.60 open silos and chimneys; −0.40 vented tanks.",
            ),  # fmt: skip
        ),
        related=("mechanical/L-3102", "mechanical/L-3005"),
        formula=_formula,
    )
)
