"""mechanical/Q-2004 — trimmed impeller diameter for a duty point."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import CURVE, SIMILARITY, scope_error

CALC_ID = "mechanical/Q-2004"


def _formula(v, ctx):
    top, q, h = v["shutoff_head"], v["flow"], v["head"]
    if v["curve_head"] >= top:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the head at the curve point must be below the head at zero flow.",
            hint="The curve must fall with the flow.",
        )
    c = (top - v["curve_head"]) / v["curve_flow"] ** 2
    if v["flow_law"] == "linear":
        ratio = math.sqrt((h + c * q * q) / top)
        flow = q / ratio
    else:
        ratio = math.sqrt((h + math.sqrt(h * h + 4.0 * top * c * q * q)) / (2.0 * top))
        flow = q / ratio**2
    if ratio > 1.0 + 1e-9:
        raise scope_error(
            CALC_ID,
            "the duty lies above the curve of the full impeller.",
            "Use a larger impeller, a higher speed or another pump.",
        )
    if ratio < 0.8:
        ctx.warn(
            "large_cut",
            f"The impeller loses {100.0 * (1.0 - ratio):.0f} % of its diameter. Efficiency and the law itself suffer; "
            "ask the maker for the least diameter.",
        )
    d = ratio * v["impeller_diameter"]
    return {
        "trimmed_diameter": d,
        "diameter_ratio": ratio,
        "cut": v["impeller_diameter"] - d,
        "full_flow": flow,
        "full_head": h / ratio**2,
        "power_ratio": q * ratio**2 / flow,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Trimmed impeller diameter for a duty point",
        version="1.0.0",
        summary="Diameter to which an impeller must be cut so that its curve passes through a wanted flow and head, by two forms of the trimming law, from the head at zero flow and one point of the full curve.",
        keywords=(
            "impeller trimming",
            "trim diameter",
            "cut impeller",
            "pump oversize",
            "affinity laws diameter",
            "叶轮切割",
            "切割定律",
            "叶轮车削",
            "切割量",
            "泵扬程过高",
        ),
        inputs=(
            Param(
                "impeller_diameter",
                "Diameter of the full impeller.",
                unit="mm",
                symbol="D_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shutoff_head",
                "Head of the full impeller at zero flow.",
                unit="m",
                symbol="H_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "curve_flow",
                "Flow of a point on the curve of the full impeller near the duty.",
                unit="m**3/h",
                symbol="Q_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("curve_head", "Head of that point.", unit="m", symbol="H_1", hard_min=0.0, hard_min_exclusive=True),
            Param("flow", "Wanted flow.", unit="m**3/h", symbol="Q", hard_min=0.0, hard_min_exclusive=True),
            Param("head", "Wanted head.", unit="m", symbol="H", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "flow_law",
                "How the flow follows the diameter: linear (outlet width grows as the impeller is cut or stays in proportion, common for radial impellers) or quadratic (outlet width and angle stay as they are).",
                kind="choice",
                choices=("linear", "quadratic"),
                required=False,
                default="linear",
                default_reason="the form used by mechanical/P-339",
            ),
        ),
        outputs=(
            Output("trimmed_diameter", "Diameter after the cut.", "mm", "D_2"),
            Output("diameter_ratio", "Trimmed over full diameter.", "1", "r_D"),
            Output("cut", "Reduction of the diameter.", "mm", "ΔD"),
            Output("full_flow", "Point of the full curve that moves to the duty: its flow.", "m**3/h", "Q_f"),
            Output("full_head", "Head of that point.", "m", "H_f"),
            Output("power_ratio", "Hydraulic power at the duty over that of the point it came from.", "1", "r_P"),
        ),
        formulas=(
            "H = H_0 − c·Q², c = (H_0 − H_1)/Q_1²",
            "linear: r_D² = (H + c·Q²)/H_0",
            "quadratic: H_0·r_D⁴ − H·r_D² − c·Q² = 0",
            "D_2 = r_D·D_1, ΔD = D_1 − D_2",
            "H_f = H/r_D², Q_f = Q/r_D or Q/r_D², r_P = Q·H/(Q_f·H_f)",
        ),
        assumptions=(
            "The head falls with the square of the flow.",
            "Speed and liquid stay the same.",
        ),
        limitations=(
            "A trimmed impeller is not similar to the full one. Real pumps often lose more head than calculated, so cut in steps and test, or use the curves of the maker.",
            "The efficiency falls with the cut and the needed NPSH can rise.",
        ),
        sources=(
            CURVE,
            SIMILARITY,
        ),
        related=(
            "mechanical/P-339",
            "mechanical/Q-2003",
            "mechanical/P-341",
        ),
        formula=_formula,
    )
)
