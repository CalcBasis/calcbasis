"""mechanical/F-9306 — size of a compressed air dryer with correction factors."""

from __future__ import annotations

from calcbasis import Calculation, Output, Source, register

from ._oil import positive

SMC_IDF = Source(
    title="Refrigerated air dryer series IDF, catalog ES30-19 (model selection)",
    publisher="SMC Corporation",
    license_status="method_cited",
    section="Model selection: corrected air flow capacity",
    url="https://www.smcpneumatics.com/assets/images/pdf/es30-19-idf.pdf",
    note="Read for the method, flow over the product of four factors, and its two worked examples. The factors differ "
    "between models and makers, so they are inputs; the tables are not copied here.",
)

CALC_ID = "mechanical/F-9306"

FACTORS = ("inlet_factor", "ambient_factor", "pressure_factor", "dew_point_factor")


def _formula(v, ctx):
    total = 1.0
    for name in FACTORS:
        total *= v[name]
    out = {"total_factor": total, "needed_rated_flow": v["flow"] / total}
    rated = v["rated_flow"]
    if rated is not None:
        out["dryer_capacity"] = rated * total
        out["use"] = v["flow"] / (rated * total)
        if v["flow"] > rated * total * (1.0 + 1e-9):
            ctx.warn("dryer_too_small", "The dryer does not reach the dew point at this flow under these conditions.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Compressed air dryer size with correction factors",
        version="1.0.0",
        summary=(
            "Rated flow a refrigerated or adsorption dryer must have when the inlet air is warmer, the room "
            "hotter, the pressure lower or the dew point deeper than in the data sheet, and what a given dryer "
            "still dries under those conditions."
        ),
        keywords=(
            "compressed air dryer sizing",
            "dryer correction factors",
            "refrigerated dryer selection",
            "dryer inlet temperature derating",
            "dryer capacity at lower pressure",
            "冷干机 选型",
            "干燥机 修正系数",
            "冷冻式干燥机 处理量",
            "吸附式干燥机 选型",
            "干燥机 进气温度 修正",
        ),
        inputs=(
            positive("flow", "Largest air flow to be dried, as free air.", "m**3/min", "Q"),
            positive(
                "inlet_factor",
                "Factor of the maker for the temperature of the inlet air.",
                "1",
                "f_A",
                required=False,
                default=1.0,
                default_reason="rated inlet temperature",
            ),
            positive(
                "ambient_factor",
                "Factor for the temperature of the room or the cooling water.",
                "1",
                "f_B",
                required=False,
                default=1.0,
                default_reason="rated ambient temperature",
            ),
            positive(
                "pressure_factor",
                "Factor for the pressure of the inlet air.",
                "1",
                "f_C",
                required=False,
                default=1.0,
                default_reason="rated pressure",
            ),
            positive(
                "dew_point_factor",
                "Factor for the pressure dew point.",
                "1",
                "f_D",
                required=False,
                default=1.0,
                default_reason="rated dew point",
            ),
            positive("rated_flow", "Rated flow of a dryer, to check it.", "m**3/min", "Q_N", required=False),
        ),
        outputs=(
            Output("needed_rated_flow", "Rated flow the dryer must have.", "m**3/min", "Q_n"),
            Output("total_factor", "Product of the factors.", "1", "f"),
            Output("dryer_capacity", "Flow the given dryer dries under these conditions.", "m**3/min", "Q_c"),
            Output("use", "Flow over that capacity.", "1", "x_Q"),
        ),
        formulas=(
            "f = f_A·f_B·f_C·f_D",
            "Q_n = Q/f",
            "Q_c = f·Q_N, x_Q = Q/Q_c",
        ),
        assumptions=(
            (
                "The factors are those by which the maker multiplies the rated flow, so a harder condition has a "
                "factor below 1."
            ),
        ),
        limitations=(
            ("Some makers print factors to multiply the needed flow with: enter their reciprocal."),
            ("The factors belong to one series of one maker and to its own rated conditions; do not mix them."),
            ("The dew point comes from the use, see mechanical/F-9003."),
        ),
        sources=(SMC_IDF,),
        related=(
            "mechanical/F-9003",
            "mechanical/F-9004",
            "mechanical/F-9302",
        ),
        formula=_formula,
    )
)
