"""mechanical/U-6306 — mean conversion of solids of several sizes."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import bisect, exp_or_zero, one_of, own, positive
from ._thermal import gauss

CALC_ID = "mechanical/U-6306"


def _progress(control: str, left: float) -> float:
    """Time over complete time when this share of the radius is left as core."""
    if control == "film":
        return 1.0 - left**3
    return 1.0 - left if control == "reaction" else 1.0 - 3.0 * left**2 + 2.0 * left**3


def _reached(control: str, y: float) -> float:
    """Conversion at the time y over complete time."""
    if y >= 1.0:
        return 1.0
    if control == "film":
        return y
    if control == "reaction":
        return 1.0 - (1.0 - y) ** 3
    left = 0.5 - math.sin(math.asin(2.0 * y - 1.0) / 3.0)
    return 1.0 - left**3


def _formula(v, ctx):
    control, stirred = v["control"], v["flow"] == "stirred"
    power = 1.0
    if control != "reaction":
        power = 2.0
    whole = sum(r["share"] for r in v["sizes"])
    rows = [(v["reference_time"] * (r["size"] / v["reference_size"]) ** power, r["share"] / whole) for r in v["sizes"]]

    def one(full, time):
        if not stirred:
            return _reached(control, time / full)
        # over the radius r of the core, x = 1 − r³, where the integrand is smooth
        return gauss(lambda r: 3.0 * r * r * exp_or_zero(-full * _progress(control, r) / time), 0.0, 1.0, 200)

    def mean(time):
        return sum(w * one(full, time) for full, w in rows)

    longest = max(full for full, _ in rows)
    if one_of(CALC_ID, v, ("conversion", "time")) == "time":
        time = v["time"]
    else:
        target, low, high = v["conversion"], math.log(longest) - 30.0, math.log(longest) + 20.0
        time = math.exp(bisect(lambda u: mean(math.exp(u)) - target, low, high, 60))
    return {
        "conversion_result": mean(time),
        "time_result": time,
        "longest_time": longest,
        "least_conversion": one(longest, time),
        "bed_ratio": time / 60.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Mean conversion of solids of several sizes in a kiln, on a belt or in a fluidized bed",
        version="1.0.0",
        summary=(
            "Mean conversion of a feed of particles of several sizes that react by the shrinking core model, in "
            "plug flow with one time for all or in a stirred bed with spread residence times, or the time for a "
            "wanted conversion."
        ),
        keywords=(
            "particle size distribution conversion",
            "solids residence time",
            "fluidized bed roaster",
            "rotary kiln conversion",
            "shrinking core mixture of sizes",
            "mixed flow solids",
            "混合粒径",
            "平均转化率",
            "沸腾焙烧",
            "回转窑",
            "固体停留时间",
            "全混流",
        ),
        inputs=(
            Param(
                "sizes",
                "Size classes of the feed.",
                kind="table",
                min_rows=1,
                max_rows=20,
                fields=(
                    positive("size", "Diameter of the class.", "mm", "d_i"),
                    positive("share", "Mass of the class; only the ratios matter.", "1", "w_i"),
                ),
            ),
            Param(
                "control",
                "What limits the reaction: gas film, layer of product or reaction at the core.",
                kind="choice",
                choices=("film", "layer", "reaction"),
            ),
            positive("reference_size", "Diameter for which the complete time is known.", "mm", "d_r"),
            positive("reference_time", "Time for complete conversion at this diameter (see U-6301).", "min", "θ_r"),
            Param(
                "flow",
                "Way of the solids: the same time for all, or a stirred bed.",
                kind="choice",
                choices=("plug_flow", "stirred"),
                default="plug_flow",
                default_reason="belt, kiln or batch",
            ),
            Param(
                "conversion",
                "Wanted mean conversion. Give this or the time.",
                unit="1",
                symbol="X_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.99999,
                required=False,
            ),
            positive("time", "Time in the reactor; in a stirred bed the mean time.", "min", "θ_g", required=False),
        ),
        outputs=(
            Output("conversion_result", "Mean conversion.", "1", "X_m"),
            Output("time_result", "Time, in a stirred bed the mean time.", "min", "θ"),
            Output("longest_time", "Complete time of the largest class.", "min", "θ_l"),
            Output("least_conversion", "Conversion of the largest class.", "1", "X_l"),
            Output("bed_ratio", "Solids in the bed per flow of feed at the mean time.", "kg/(kg/h)", "m_F"),
        ),
        formulas=(
            "θ_i = θ_r·(d_i/d_r)^a, a = 1 (reaction), 2 (layer, film)",
            "θ/θ_i = X (film), 1 − 3·(1 − X)^(2/3) + 2·(1 − X) (layer), 1 − (1 − X)^(1/3) (reaction)",
            "stirred: X_i = ∫exp(−θ_i·p(X)/θ) dX from 0 to 1, with p = θ/θ_i of the line above",
            "X_m = Σw_i·X_i/Σw_i",
        ),
        assumptions=(
            (
                "Spheres that keep their size, one controlling step, constant gas and temperature. The film is that "
                "of small particles that move with the gas, so its coefficient falls with the diameter."
            ),
            "In the stirred bed all sizes have the same spread of times, that of an ideal stirred tank.",
        ),
        limitations=(
            "Fines that are carried out of a fluidized bed stay shorter.",
            (
                "For coarse particles in a fast gas the film time grows with a power of the size nearer to 1.5 than "
                "to 2."
            ),
        ),
        sources=(
            own(
                "Shrinking core model over the sizes and the residence times",
                "Conversion of each class at each time, weighted with the mass and with the spread of the times, integrated by parts.",
            ),
        ),
        related=(
            "mechanical/U-6301",
            "mechanical/U-4003",
        ),
        formula=_formula,
    )
)
