"""mechanical/F-3004 — return flow of a single-rod cylinder, for sizing valves, filters and lines."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import BORE, MECHANICS, NPTEL_CYLINDERS, ROD, ROD_FITS, areas

CALC_ID = "mechanical/F-3004"


def _formula(v, ctx):
    a1, a2, _ = areas(v["bore_diameter"], v["rod_diameter"])
    ratio = a1 / a2
    extending, retracting = v["flow"] / ratio, v["flow"] * ratio
    rated = v["rated_flow"]
    if rated is not None and retracting > rated:
        ctx.warn(
            "return_flow_above_rating",
            f"Retracting, {retracting:.4g} L/min flows back from the piston side, more than the rated flow of "
            f"{rated:g} L/min.",
        )
    return {"return_flow_retracting": retracting, "return_flow_extending": extending, "area_ratio": ratio}


register(
    Calculation(
        id=CALC_ID,
        name="Return flow of a hydraulic cylinder (flow intensification by the area ratio)",
        version="1.0.0",
        summary=(
            "Flow that leaves a single-rod cylinder while a given flow enters: Q/φ when it extends and Q·φ when it "
            "retracts, with φ = A_1/A_2. When retracting, the return line, its filter and the directional valve "
            "carry more than the pump delivers; give their rated flow to have it compared."
        ),
        keywords=(
            "return flow",
            "flow intensification",
            "area ratio",
            "return line sizing",
            "return filter",
            "directional valve size",
            "回油流量",
            "流量放大",
            "回油管",
            "面积比",
        ),
        inputs=(
            BORE,
            ROD,
            Param(
                "flow",
                "Flow that enters the cylinder.",
                unit="L/min",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rated_flow",
                "Rated flow of the valve, filter or line in the return, to compare with.",
                unit="L/min",
                symbol="Q_N",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("return_flow_retracting", "Return flow from the piston side when retracting.", "L/min", "Q_r2"),
            Output("return_flow_extending", "Return flow from the rod side when extending.", "L/min", "Q_r1"),
            Output("area_ratio", "Piston area over annulus area.", "1", "φ"),
        ),
        formulas=("φ = D²/(D² − d²)", "Q_r1 = Q/φ", "Q_r2 = Q·φ"),
        assumptions=("Incompressible oil and a constant speed.",),
        limitations=("A decompression surge when a valve opens a pressurised side can exceed this flow for a moment.",),
        checks=(ROD_FITS,),
        sources=(MECHANICS, NPTEL_CYLINDERS),
        related=("mechanical/F-3001", "mechanical/F-3003"),
        formula=_formula,
    )
)
