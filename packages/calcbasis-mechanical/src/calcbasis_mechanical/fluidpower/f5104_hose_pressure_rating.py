"""mechanical/F-5104 — pressure rating of a hydraulic hose."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._oil import positive

CROSS_HOSE = Source(
    title="Hydraulic Hose Pressure Ratings: Working Pressure vs Burst Pressure",
    publisher="Cross Company",
    license_status="method_cited",
    url="https://www.crossco.com/resources/technical/hydraulic-pressure-ratings/",
    note="Read for the rule that the rating must cover the highest pressure with its spikes, and for the factor of 4 "
    "between burst and working pressure with the example of 5000 and 20 000 psi. ISO 17165-2 was not read.",
)

CALC_ID = "mechanical/F-5104"


def _formula(v, ctx):
    highest = max(v["working_pressure"], v["peak_pressure"] or 0.0)
    factor, warm = v["design_factor"], v["temperature_factor"]
    needed = highest / warm
    out = {"needed_rating": needed, "needed_burst_pressure": factor * needed, "highest_pressure": highest}
    rating = v["hose_rating"]
    if rating is not None:
        burst = v["burst_pressure"] if v["burst_pressure"] is not None else factor * rating
        out["use_of_rating"] = needed / rating
        out["burst_factor"] = burst * warm / highest
        out["allowed_pressure"] = rating * warm
        if needed > rating * (1.0 + 1e-9):
            ctx.warn("hose_rating_too_low", "The highest pressure with its peaks is above what this hose may carry.")
        if burst < factor * rating * (1.0 - 1e-9):
            ctx.warn(
                "low_burst_pressure", "The burst pressure of this hose is less than the design factor times its rating."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic hose pressure rating with spikes and the 4:1 burst factor",
        version="1.0.0",
        summary=(
            "Working pressure a hose must be rated for when pressure peaks and a warm hose are taken into "
            "account, the burst pressure that goes with it, and how much of the rating of a chosen hose is used."
        ),
        keywords=(
            "hydraulic hose pressure rating",
            "hose burst pressure 4:1",
            "hose working pressure selection",
            "pressure spikes hose",
            "hose safety factor",
            "软管压力等级",
            "胶管 工作压力 选择",
            "软管 爆破压力 4倍",
            "胶管 安全系数",
            "软管 压力峰值",
        ),
        inputs=(
            positive(
                "working_pressure",
                "Highest steady pressure in the hose, usually the setting of the relief valve.",
                "bar",
                "p_w",
            ),
            positive("peak_pressure", "Highest pressure peak, measured or calculated.", "bar", "p_s", required=False),
            positive(
                "design_factor",
                "Burst pressure over working pressure.",
                "1",
                "k_B",
                required=False,
                default=4.0,
                default_reason="usual for hydraulic hoses in motion",
                soft_min=4.0,
                range_reason="hydraulic hoses are rated with a factor of 4",
            ),
            Param(
                "temperature_factor",
                "Share of the rating left at the temperature of the hose, from its data sheet.",
                symbol="k_T",
                required=False,
                default=1.0,
                default_reason="rubber hose within its temperature range",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            positive(
                "hose_rating", "Working pressure printed on the hose you have in mind.", "bar", "p_N", required=False
            ),
            positive(
                "burst_pressure", "Its burst pressure, if the data sheet gives one.", "bar", "p_B", required=False
            ),
        ),
        outputs=(
            Output("needed_rating", "Working pressure the hose must be rated for.", "bar", "p_n"),
            Output("needed_burst_pressure", "Burst pressure that goes with it.", "bar", "p_Bn"),
            Output("highest_pressure", "Highest pressure in the hose.", "bar", "p_max"),
            Output("use_of_rating", "Needed rating over that of the hose; at most 1.", "1", "x"),
            Output("burst_factor", "Burst pressure over the highest pressure.", "1", "k"),
            Output("allowed_pressure", "Highest pressure this hose may carry when warm.", "bar", "p_a"),
        ),
        formulas=(
            "p_max = max(p_w, p_s)",
            "p_n = p_max/k_T",
            "p_Bn = k_B·p_n",
            "x = p_n/p_N, p_a = k_T·p_N",
            "k = k_T·p_B/p_max, p_B = k_B·p_N where not given",
        ),
        assumptions=(("Short peaks count like a steady pressure."),),
        limitations=(
            ("The weakest part rules: hose end and port can carry less than the hose."),
            (
                "The number of pressure cycles, sharp bends, rubbing and heat shorten the life well below what "
                "the rating suggests."
            ),
        ),
        sources=(CROSS_HOSE,),
        related=(
            "mechanical/F-8201",
            "mechanical/F-8203",
            "mechanical/F-5107",
            "mechanical/F-5112",
        ),
        formula=_formula,
    )
)
