"""mechanical/S-4011 — shortcut distillation after Fenske, Underwood and Gilliland."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Check, Output, Param, register

from ._common import SHORTCUT, WANKAT, positive

CALC_ID = "mechanical/S-4011"


def gilliland(x: float) -> float:
    """Molokanov's fit of the Gilliland chart: (N − N_min)/(N + 1) from (R − R_min)/(R + 1)."""
    return 1.0 - math.exp((1.0 + 54.4 * x) / (11.0 + 117.2 * x) * (x - 1.0) / math.sqrt(x))


def _formula(v, ctx):
    rows = v["components"]
    count = len(rows)
    lk, hk = int(v["light_key"]) - 1, int(v["heavy_key"]) - 1
    if lk >= count or hk >= count or lk == hk:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: light_key and heavy_key must be two different rows of the table.",
            hint=f"The table has {count} rows; count them from 1.",
        )
    alpha = [r["volatility"] / rows[hk]["volatility"] for r in rows]
    total = sum(r["feed_share"] for r in rows)
    if abs(total - 1.0) > 0.01:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the feed shares add up to {total:.4g}, not to 1.",
            hint="Give the mole fractions of all components of the feed.",
        )
    z = [r["feed_share"] / total for r in rows]
    if alpha[lk] <= 1.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the light key must be more volatile than the heavy key.",
            hint="Swap light_key and heavy_key, or check the volatilities.",
        )
    if any(1.0 < a < alpha[lk] for i, a in enumerate(alpha) if i != lk):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a component boils between the two keys. No result is returned.",
            hint="Choose keys that are neighbours in volatility; otherwise Underwood's method needs more roots.",
        )
    up, down = v["light_recovery"], v["heavy_recovery"]
    heavy_ratio = (1.0 - down) / down
    stages = math.log(up / (1.0 - up) / heavy_ratio) / math.log(alpha[lk])
    if stages <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the recoveries ask for no separation.",
            hint="Give the share of the light key that goes to the top and of the heavy key to the bottom.",
        )
    top = []
    for a, x in zip(alpha, z, strict=True):
        ratio = math.exp(min(math.log(heavy_ratio) + stages * math.log(a), 700.0))
        top.append(x * ratio / (1.0 + ratio))
    distillate = sum(top)
    q = v["feed_quality"]

    def feed_line(theta: float) -> float:
        return sum(a * x / (a - theta) for a, x in zip(alpha, z, strict=True)) - (1.0 - q)

    low, high = 1.0, alpha[lk]
    for _ in range(200):
        theta = 0.5 * (low + high)
        if feed_line(theta) > 0.0:
            high = theta
        else:
            low = theta
    theta = 0.5 * (low + high)
    minimum = sum(a * d / (a - theta) for a, d in zip(alpha, top, strict=True)) / distillate - 1.0
    if minimum <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the separation needs no reflux by this method. No result is returned.",
            hint="A subcooled feed or an easy separation; check the feed quality and the recoveries.",
        )
    if v["reflux_ratio"] is not None:
        reflux = v["reflux_ratio"]
    else:
        reflux = v["reflux_factor"] * minimum
    if reflux <= minimum:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the reflux ratio must be above the minimum of {minimum:.4g}.",
            hint="Usual columns run at 1.05 to 1.5 times the minimum.",
        )
    x = (reflux - minimum) / (reflux + 1.0)
    y = gilliland(x)
    ideal = (stages + y) / (1.0 - y)
    bottom = 1.0 - distillate
    split = (bottom / distillate * z[hk] / z[lk] * ((z[lk] - top[lk]) / bottom / (top[hk] / distillate)) ** 2) ** 0.206
    return {
        "ideal_stages": ideal,
        "minimum_stages": stages,
        "minimum_reflux": minimum,
        "reflux": reflux,
        "distillate_share": distillate,
        "underwood_root": theta,
        "stages_above_feed": ideal * split / (1.0 + split),
        "light_key_top": top[lk] / distillate,
        "heavy_key_bottom": (z[hk] - top[hk]) / bottom,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shortcut distillation: stages, minimum reflux and feed stage",
        version="1.0.0",
        summary=(
            "Ideal stages of a distillation column for several components without a stage by stage calculation. "
            "Fenske gives the least number of stages, Underwood the least reflux, Gilliland the stages at your "
            "reflux and Kirkbride the place of the feed."
        ),
        keywords=(
            "shortcut distillation",
            "Fenske equation",
            "Underwood equation",
            "Gilliland correlation",
            "minimum reflux ratio",
            "minimum number of stages",
            "Kirkbride feed stage",
            "multicomponent distillation",
            "精馏简捷计算",
            "芬斯克方程",
            "最小回流比",
            "最少理论板数",
            "吉利兰关联",
            "进料板位置",
            "多组分精馏",
        ),
        inputs=(
            Param(
                "components",
                "All components of the feed.",
                kind="table",
                fields=(
                    positive("volatility", "Relative volatility, to any common component.", "1", "α_i"),
                    positive("feed_share", "Mole fraction in the feed.", "1", "z_i", hard_max=1.0),
                ),
                min_rows=2,
                max_rows=30,
            ),
            positive("light_key", "Row of the light key in the table, counted from 1.", "1", "i_LK", whole=True),
            positive("heavy_key", "Row of the heavy key in the table, counted from 1.", "1", "i_HK", whole=True),
            Param(
                "light_recovery",
                "Share of the light key in the feed that leaves at the top.",
                symbol="r_LK",
                hard_min=0.0,
                hard_max=1.0,
                hard_min_exclusive=True,
            ),
            Param(
                "heavy_recovery",
                "Share of the heavy key in the feed that leaves at the bottom.",
                symbol="r_HK",
                hard_min=0.0,
                hard_max=1.0,
                hard_min_exclusive=True,
            ),
            Param(
                "feed_quality",
                "Liquid share of the feed: 1 for boiling liquid, 0 for saturated vapour, above 1 if subcooled.",
                symbol="q",
                required=False,
                default=1.0,
                default_reason="feed at its boiling point",
                hard_min=-5.0,
                hard_max=5.0,
            ),
            positive(
                "reflux_ratio", "Reflux ratio to use; without it reflux_factor applies.", "1", "R", required=False
            ),
            positive(
                "reflux_factor",
                "Reflux ratio over the minimum, used without reflux_ratio.",
                "1",
                "f_R",
                required=False,
                default=1.3,
                default_reason="middle of the usual range of 1.05 to 1.5",
            ),
        ),
        checks=(
            Check(
                "recovery_below_one",
                "hard",
                "Both recoveries must be below 1",
                lambda v: v["light_recovery"] < 1.0 and v["heavy_recovery"] < 1.0,
                hint="A complete separation needs endless stages; give for example 0.99.",
            ),
        ),
        outputs=(
            Output("ideal_stages", "Ideal stages at the reflux ratio, reboiler included.", "1", "N"),
            Output("minimum_stages", "Least number of stages, at total reflux.", "1", "N_min"),
            Output("minimum_reflux", "Least reflux ratio, with endless stages.", "1", "R_min"),
            Output("reflux", "Reflux ratio used.", "1", "R_u"),
            Output("distillate_share", "Distillate over feed, in moles.", "1", "x_D"),
            Output("stages_above_feed", "Stages above the feed.", "1", "N_R"),
            Output("underwood_root", "Root of Underwood's first equation.", "1", "θ"),
            Output("light_key_top", "Mole fraction of the light key in the distillate.", "1", "x_LK"),
            Output("heavy_key_bottom", "Mole fraction of the heavy key in the bottoms.", "1", "x_HK"),
        ),
        formulas=(
            "N_min = ln{[r_LK/(1 − r_LK)]·[r_HK/(1 − r_HK)]}/ln α_LK, α to the heavy key",
            "d_i = z_i·k_i/(1 + k_i), k_i = α_i^N_min·(1 − r_HK)/r_HK, x_D = Σ d_i",
            "Σ α_i·z_i/(α_i − θ) = 1 − q, 1 < θ < α_LK",
            "R_min = Σ α_i·d_i/(α_i − θ)/x_D − 1",
            "R_u = R or f_R·R_min, X = (R_u − R_min)/(R_u + 1)",
            "Y = 1 − exp[(1 + 54.4·X)/(11 + 117.2·X)·(X − 1)/√X], N = (N_min + Y)/(1 − Y)",
            "N_R/(N − N_R) = [(1 − x_D)/x_D·z_HK/z_LK·(x_LK,B/x_HK,D)²]^0.206",
        ),
        assumptions=(
            ("Constant relative volatilities and constant molar flows in both sections; total condenser."),
            ("The other components split as at total reflux."),
        ),
        limitations=(
            (
                "The Gilliland chart is known to about 7 %, in bad cases 30 %; use the result as a start for a "
                "simulation."
            ),
            ("Azeotropes and strongly non-ideal mixtures are outside the method."),
            ("Real trays follow with the efficiency in mechanical/S-4010."),
        ),
        sources=(
            SHORTCUT,
            WANKAT,
        ),
        related=(
            "mechanical/S-4012",
            "mechanical/S-4010",
            "mechanical/S-4001",
        ),
        formula=_formula,
    )
)
