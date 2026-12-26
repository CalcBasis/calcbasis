"""mechanical/X-7107 — least vapour of a binary column."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._common import bisect, inner_fraction, positive, scope_error, value_error

CALC_ID = "mechanical/X-7107"


HALVORSEN = Source(
    title="Minimum energy requirements in complex distillation arrangements (doctoral thesis), chapter 2",
    publisher="I. J. Halvorsen, Norwegian University of Science and Technology",
    year=2001,
    license_status="method_cited",
    url="https://skoge.folk.ntnu.no/publications/thesis/2001_halvorsen/ThesisHalvorsen2001-www.pdf",
    note="Least vapour of a binary column for sharp and other splits.",
)


def _formula(v, ctx):
    a, z, q = v["relative_volatility"], v["feed_fraction"], v["feed_quality"]
    light, heavy, feed = v["light_recovery"], v["heavy_recovery"], v["feed_flow"]
    if light <= heavy:
        raise value_error(CALC_ID, "the light component must go to the top more than the heavy one.", "Check both.")
    edge = 1e-14 * (a - 1.0)
    root = bisect(lambda t: a * z / (a - t) + (1.0 - z) / (1.0 - t) - (1.0 - q), 1.0 + edge, a - edge, 200)
    top = feed * (a * light * z / (a - root) + heavy * (1.0 - z) / (1.0 - root))
    out_top = feed * (light * z + heavy * (1.0 - z))
    bottom = top - (1.0 - q) * feed
    if top <= out_top or bottom <= 0.0:
        raise scope_error(
            CALC_ID, "a single stage at the feed makes this separation.", "Take a flash, mechanical/X-1403."
        )
    rest = feed - out_top
    out = {
        "underwood_root": root,
        "distillate": out_top,
        "top_vapor": top,
        "bottom_vapor": bottom,
        "minimum_reflux": top / out_top - 1.0,
        "distillate_fraction": feed * light * z / out_top,
        "bottoms_fraction": feed * (1.0 - light) * z / rest,
    }
    if v["latent_heat"] is not None:
        out["reboiler_duty"] = bottom * v["latent_heat"] / 3600.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Least energy of a binary column for given recoveries",
        version="1.0.0",
        summary=(
            "Least vapour and least reflux of a column for two components when the recoveries of both are given, "
            "for any condition of the feed, with the heat for the reboiler."
        ),
        keywords=(
            "minimum energy distillation",
            "minimum vapour flow binary",
            "King formula minimum reflux",
            "Underwood binary recoveries",
            "non-sharp split minimum energy",
            "二元精馏最小能耗",
            "最小汽化量",
            "最小回流 回收率",
            "非清晰分割",
            "最小再沸热量",
        ),
        inputs=(
            Param(
                "relative_volatility",
                "Relative volatility of the light over the heavy component.",
                symbol="α",
                hard_min=1.001,
                hard_max=10000.0,
            ),
            inner_fraction("feed_fraction", "Mole fraction of the light component in the feed.", "z"),
            Param(
                "feed_quality",
                "Condition of the feed: 1 for a boiling liquid, 0 for a saturated vapour.",
                symbol="q",
                default=1.0,
                default_reason="boiling liquid",
                hard_min=-5.0,
                hard_max=5.0,
            ),
            Param(
                "light_recovery",
                "Share of the light component that leaves at the top.",
                symbol="r_L",
                default=1.0,
                default_reason="sharp split",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "heavy_recovery",
                "Share of the heavy component that leaves at the top.",
                symbol="r_H",
                default=0.0,
                default_reason="sharp split",
                hard_min=0.0,
                hard_max=1.0,
            ),
            positive("feed_flow", "Feed.", "kmol/h", "F", default=1.0, default_reason="results per kmol/h"),
            positive("latent_heat", "Heat of vaporization of the bottoms.", "kJ/kmol", "λ", required=False),
        ),
        outputs=(
            Output("underwood_root", "Root between 1 and α.", "1", "θ"),
            Output("distillate", "Distillate.", "kmol/h", "D"),
            Output("top_vapor", "Least vapour above the feed.", "kmol/h", "V_T"),
            Output("bottom_vapor", "Least vapour from the reboiler.", "kmol/h", "V_B"),
            Output("minimum_reflux", "Least reflux ratio.", "1", "R_m"),
            Output("distillate_fraction", "Mole fraction of the light component in the distillate.", "1", "x_D"),
            Output("bottoms_fraction", "Mole fraction of the light component in the bottoms.", "1", "x_W"),
            Output("reboiler_duty", "Least heat for the reboiler.", "kW", "Q_R"),
        ),
        formulas=(
            "α·z/(α − θ) + (1 − z)/(1 − θ) = 1 − q",
            "D = F·[r_L·z + r_H·(1 − z)]",
            "V_T = F·[α·r_L·z/(α − θ) + r_H·(1 − z)/(1 − θ)]",
            "V_B = V_T − (1 − q)·F",
            "R_m = V_T/D − 1",
            "sharp split: V_T = F/(α − 1) + D for q = 1, V_B = F/(α − 1) for q = 0",
            "Q_R = λ·V_B",
        ),
        assumptions=(
            "Constant relative volatility and constant molar flows; endless trays with the pinch at the feed.",
        ),
        limitations=(
            "A real column needs 5 to 30 % more vapour, depending on its trays.",
            "Mixtures with an inflected equilibrium can pinch elsewhere: see mechanical/X-2010.",
        ),
        sources=(HALVORSEN,),
        related=(
            "mechanical/S-4011",
            "mechanical/S-4012",
            "mechanical/X-2010",
            "mechanical/X-7101",
            "mechanical/X-7001",
        ),
        formula=_formula,
    )
)
