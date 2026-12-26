"""mechanical/X-2102 — minimum reflux with components between the keys (Underwood)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._common import bisect, inner_fraction, own, positive, scope_error, value_error

CALC_ID = "mechanical/X-2102"


UNDERWOOD = own(
    "Underwood equations for all roots between the keys",
    "The roots follow from the feed; the vapour and the shares of the middle components from one linear equation for each root.",
)
HALVORSEN = Source(
    title="Minimum energy requirements in complex distillation arrangements, doctoral thesis",
    publisher="I. J. Halvorsen, NTNU",
    year=2001,
    license_status="method_cited",
    url="https://skoge.folk.ntnu.no/publications/thesis/2001_halvorsen/ThesisHalvorsen2001-www.pdf",
    note="Chapter 2 and 3: use of all common roots when components distribute.",
)


def _solve(rows):
    """Linear equations by elimination; each row ends with its right side."""
    n = len(rows)
    for i in range(n):
        lead = max(range(i, n), key=lambda k: abs(rows[k][i]))
        rows[i], rows[lead] = rows[lead], rows[i]
        for k in range(n):
            if k != i:
                part = rows[k][i] / rows[i][i]
                rows[k] = [a - part * b for a, b in zip(rows[k], rows[i], strict=True)]
    return [rows[i][n] / rows[i][i] for i in range(n)]


def _formula(v, ctx):
    rows, light, heavy = v["components"], round(v["light_key"]) - 1, round(v["heavy_key"]) - 1
    if max(light, heavy) >= len(rows) or light >= heavy:
        raise value_error(CALC_ID, "the light key must be a row above the heavy key.", "Rows are counted from 1.")
    feeds, alpha = [r["feed"] for r in rows], [r["volatility"] for r in rows]
    if any(b >= a * (1.0 - 1e-6) for a, b in zip(alpha, alpha[1:], strict=False)):
        raise value_error(
            CALC_ID, "the volatility must fall from row to row.", "Sort the table; join components that boil alike."
        )
    side = (1.0 - v["feed_liquid"]) * sum(feeds)

    def feed_side(t):
        return sum(a * f / (a - t) for a, f in zip(alpha, feeds, strict=True)) - side

    # Between two volatilities the sum climbs from minus to plus infinity
    roots = [bisect(feed_side, alpha[i + 1], alpha[i]) for i in range(light, heavy)]
    split = [f if i < light else 0.0 for i, f in enumerate(feeds)]
    split[light] = v["light_recovery"] * feeds[light]
    split[heavy] = (1.0 - v["heavy_recovery"]) * feeds[heavy]
    middle = range(light + 1, heavy)
    lines = []
    for t in roots:
        known = sum(a * d / (a - t) for a, d in zip(alpha, split, strict=True))
        lines.append([1.0, *(-alpha[i] / (alpha[i] - t) for i in middle), known])
    vapor, *shares = _solve(lines)
    for i, d in zip(middle, shares, strict=True):
        if not 0.0 <= d <= feeds[i]:
            raise scope_error(
                CALC_ID,
                f"with these recoveries component {i + 1} goes to one product only.",
                "Take it as a key, or sharper recoveries.",
            )
        split[i] = d
    total = sum(split)
    if vapor <= total:
        raise scope_error(
            CALC_ID,
            "the feed separates this far without any reflux.",
            "Check the recoveries and the state of the feed.",
        )
    out = {"minimum_reflux": vapor / total - 1.0, "minimum_vapor": vapor, "distillate": total}
    out |= {f"root_{j}": t for j, t in enumerate(roots, 1)}
    out |= {f"distillate_{i}": d for i, d in enumerate(split, 1)}
    if min(v["light_recovery"], v["heavy_recovery"]) < 0.9:
        ctx.warn(
            "loose_split",
            "Below 90 % recovery components outside the keys can distribute too; the result is then too low.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Minimum reflux with components between the keys: all roots of the Underwood equations",
        version="1.0.0",
        summary=(
            "Least vapour and reflux of a column for several components when one or more boil between the two "
            "keys, and how these components share out at that reflux."
        ),
        keywords=(
            "Underwood equations",
            "minimum reflux multicomponent",
            "distributing components",
            "sandwich components distillation",
            "Underwood roots",
            "minimum vapour flow",
            "Underwood 方程",
            "多组分 最小回流比",
            "中间组分 分配",
            "恩德伍德 方程",
            "最小汽相流量",
        ),
        inputs=(
            Param(
                "components",
                "The components, from the most to the least volatile.",
                kind="table",
                min_rows=2,
                max_rows=10,
                fields=(
                    positive("feed", "Molar flow in the feed.", "kmol/h", "f_i"),
                    positive("volatility", "Volatility relative to any one reference component.", "1", "α_i"),
                ),
            ),
            positive("light_key", "Row of the light key component.", "1", "i_L", whole=True, hard_max=10.0),
            positive("heavy_key", "Row of the heavy key component.", "1", "i_H", whole=True, hard_max=10.0),
            inner_fraction("light_recovery", "Share of the light key that goes to the distillate.", "φ_L"),
            inner_fraction("heavy_recovery", "Share of the heavy key that goes to the bottoms.", "φ_H"),
            Param(
                "feed_liquid",
                "Liquid share of the feed; above 1 for a subcooled, below 0 for a superheated feed.",
                unit="1",
                symbol="q_F",
                default=1.0,
                default_reason="boiling liquid",
                hard_min=-5.0,
                hard_max=6.0,
            ),
        ),
        outputs=(
            Output("minimum_reflux", "Least reflux ratio.", "1", "R_m"),
            Output("minimum_vapor", "Least vapour flow above the feed.", "kmol/h", "V_m"),
            Output("distillate", "Flow of the distillate.", "kmol/h", "D"),
            Output("root_1", "Root 1 of the feed equation, from the light key down.", "1", "θ_1"),
            Output("root_2", "Root 2 of the feed equation, from the light key down.", "1", "θ_2"),
            Output("root_3", "Root 3 of the feed equation, from the light key down.", "1", "θ_3"),
            Output("root_4", "Root 4 of the feed equation, from the light key down.", "1", "θ_4"),
            Output("root_5", "Root 5 of the feed equation, from the light key down.", "1", "θ_5"),
            Output("root_6", "Root 6 of the feed equation, from the light key down.", "1", "θ_6"),
            Output("root_7", "Root 7 of the feed equation, from the light key down.", "1", "θ_7"),
            Output("root_8", "Root 8 of the feed equation, from the light key down.", "1", "θ_8"),
            Output("root_9", "Root 9 of the feed equation, from the light key down.", "1", "θ_9"),
            Output("distillate_1", "Flow of component 1 in the distillate at the least reflux.", "kmol/h", "d_1"),
            Output("distillate_2", "Flow of component 2 in the distillate at the least reflux.", "kmol/h", "d_2"),
            Output("distillate_3", "Flow of component 3 in the distillate at the least reflux.", "kmol/h", "d_3"),
            Output("distillate_4", "Flow of component 4 in the distillate at the least reflux.", "kmol/h", "d_4"),
            Output("distillate_5", "Flow of component 5 in the distillate at the least reflux.", "kmol/h", "d_5"),
            Output("distillate_6", "Flow of component 6 in the distillate at the least reflux.", "kmol/h", "d_6"),
            Output("distillate_7", "Flow of component 7 in the distillate at the least reflux.", "kmol/h", "d_7"),
            Output("distillate_8", "Flow of component 8 in the distillate at the least reflux.", "kmol/h", "d_8"),
            Output("distillate_9", "Flow of component 9 in the distillate at the least reflux.", "kmol/h", "d_9"),
            Output("distillate_10", "Flow of component 10 in the distillate at the least reflux.", "kmol/h", "d_10"),
        ),
        formulas=(
            (
                "Σ α_i·f_i/(α_i − θ) = F·(1 − q_F), one root θ between each two neighbours from the light to the "
                "heavy key"
            ),
            "Σ α_i·d_i/(α_i − θ_j) = V_m for every root θ_j",
            "d_L = φ_L·f_L, d_H = (1 − φ_H)·f_H",
            "lighter than the light key: d_i = f_i, heavier than the heavy key: d_i = 0",
            "D = Σ d_i, R_m = V_m/D − 1",
        ),
        assumptions=(
            "Constant relative volatilities and constant molar flows.",
            "All components between the keys go to both products; the roots between them hold at the same time.",
        ),
        limitations=(
            "Real columns run above the least reflux, often at 1.1 to 1.5 times.",
            "No azeotropes.",
            (
                "Components outside the keys are taken as not distributed. With recoveries far from complete that is "
                "no longer true."
            ),
        ),
        sources=(
            UNDERWOOD,
            HALVORSEN,
        ),
        related=(
            "mechanical/S-4011",
            "mechanical/X-2101",
            "mechanical/X-2103",
            "mechanical/X-2105",
        ),
        formula=_formula,
    )
)
