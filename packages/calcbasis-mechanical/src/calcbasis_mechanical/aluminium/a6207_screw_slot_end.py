"""mechanical/A-6207 — screws driven into the end of an extruded profile."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._en1999 import EPS, load, passes, positive

CALC_ID = "mechanical/A-6207"
MEAN_FACTOR = 0.29
SHORT, LONG = 2.0, 6.94


def _formula(v, ctx):
    size, length = v["diameter"], v["engaged_length"]
    ratio = length / size
    one = MEAN_FACTOR * size * length * v["ultimate_strength"] / 1.0e3
    allowed = one / v["safety_factor"]
    if ratio < SHORT * (1.0 - EPS):
        ctx.warn("short_engagement", "Below two diameters the tests scatter widely. Drive the screw in further.")
    if ratio > LONG * (1.0 + EPS):
        ctx.warn("length_not_tested", "The tests end at 6.94 diameters.")
    if not 4.8 <= size <= 6.4:
        ctx.warn("size_not_tested", "The tests had screws of No. 10, No. 12 and 1/4 inch (4.83 to 6.35 mm).")
    out = {
        "mean_strength": one,
        "allowable_one": allowed,
        "allowable_load": allowed * v["count"],
        "engagement_ratio": ratio,
    }
    if v["tension"] is not None:
        out["utilization"] = v["tension"] / out["allowable_load"]
        out["needed_length"] = length * out["utilization"]
        passes(ctx, out["utilization"], "The joint")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pull-out of screws from the screw slots at the end of an aluminium extrusion",
        version="1.0.0",
        summary=(
            "Tension that pulls tapping screws out of the round screw slots at the end of an extruded aluminium profile, with "
            "the mean formula of 79 tests."
        ),
        keywords=(
            "screw slot end pull-out aluminium extrusion",
            "screw boss tapping screw parallel to extrusion",
            "transom end screw withdrawal aluminium",
            "screw port axial screw strength",
            "铝型材 端部 螺钉孔 拔出",
            "型材端面 自攻螺钉 轴向 抗拔",
            "幕墙横梁 端部螺钉 拉脱",
        ),
        inputs=(
            positive("diameter", "Nominal diameter of the screw.", "mm", "D"),
            positive("engaged_length", "Length of the screw inside the slot.", "mm", "L"),
            positive("ultimate_strength", "Tensile strength of the profile.", "MPa", "F_tu"),
            Param(
                "count",
                "Number of screws that share the force evenly.",
                symbol="n",
                hard_min=1.0,
                whole=True,
                default=1.0,
                default_reason="One screw.",
            ),
            positive(
                "safety_factor",
                "Safety factor on the mean strength.",
                "1",
                "Ω",
                hard_min=1.0,
                hard_min_exclusive=False,
                default=3.0,
                default_reason="The factor for screws in the 2020 US manual (A-1005).",
            ),
            load("tension", "Tension on the joint at service load.", "kN", "T", required=False),
        ),
        outputs=(
            Output("allowable_load", "Tension that the joint may carry.", "kN", "R_a"),
            Output("allowable_one", "Tension that one screw may carry.", "kN", "R_1"),
            Output("mean_strength", "Mean pull-out strength of one screw.", "kN", "P"),
            Output("engagement_ratio", "Engaged length in screw diameters.", "1", "r", intermediate=True),
            Output("utilization", "Tension over the allowable load.", "1", "U"),
            Output("needed_length", "Engaged length that the tension needs.", "mm", "L_req"),
        ),
        formulas=(
            "P = 0.29·D·L·F_tu",
            "R_1 = P/Ω, R_a = n·R_1",
            "r = L/D",
            "U = T/R_a, L_req = U·L",
        ),
        assumptions=(
            "The formula is the mean of the tests, not a lower bound. The safety factor has to cover the scatter.",
            "Slots with the standard dimensions of the Aluminum Design Manual, open on one side, screw along the profile.",
        ),
        limitations=(
            "Tested: 6063-T5 and 6061-T6, screws of No. 10, No. 12 and 1/4 inch, 1.16 to 6.94 diameters deep.",
            "The strength of the screw and pull-over of its head are separate checks.",
            "Screws across the length of a groove are in A-6206.",
        ),
        sources=(
            Source(
                title="Pull-Out Strength of Self Tapping Fasteners in Aluminum Screw Slot Connections (C. C. Menzemer, "
                "J. Deliwala, J. R. Kissell), Light Metal Age, October 2008",
                publisher="Light Metal Age",
                url="https://www.lightmetalage.com/",
                license_status="method_cited",
                section="Equation for P and conclusions",
                note="Method cited; text not reproduced. Read online on 2026-12-25.",
            ),
        ),
        related=("mechanical/A-6206", "mechanical/A-6205", "mechanical/A-9402"),
        formula=_formula,
    )
)
