"""mechanical/X-2105 — multicomponent column tray by tray."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import bisect, fraction, inner_fraction, own, positive, scope_error, value_error

CALC_ID = "mechanical/X-2105"


TRAYS = own(
    "Balances of all components on all stages",
    "For given equilibrium factors the balances are linear; the factors are corrected until the fractions on every stage add up to 1.",
)


def _solve(z, a, base, down, up, f, back):
    """Flows of the components in the liquid of each stage and in the distillate, for given equilibrium factors."""
    n, liquid, top = len(base), [], []
    for zi, ai in zip(z, a, strict=True):
        s = [up[j] * ai * base[j] / down[j] for j in range(n)]
        # Elimination from the top: l[j] = p[j] + g[j]·l[j + 1]
        p, g = [0.0] * n, [0.0] * n
        extra = s[0] * (1.0 - back)
        for j in range(n):
            # Pivot less 1, written without a difference so that small flows keep their digits
            if j:
                extra = s[j] * extra / (1.0 + extra)
            pivot = 1.0 + extra
            p[j] = ((zi if j == f else 0.0) + (p[j - 1] if j else 0.0)) / pivot
            g[j] = s[j + 1] / pivot if j + 1 < n else 0.0
        flow = p[:]
        for j in range(n - 2, -1, -1):
            flow[j] += g[j] * flow[j + 1]
        liquid.append(flow)
        top.append(s[0] * flow[0] * (1.0 - back))
    return liquid, top


def _shift(z, top, bottom, d):
    """Logarithm of the common factor on bottoms over distillate that gives the wanted distillate (Holland)."""
    return bisect(
        lambda u: d - sum(zi * t / (t + math.exp(u) * b) for zi, t, b in zip(z, top, bottom, strict=True) if zi > 0.0),
        -80.0,
        80.0,
        80,
    )


def _formula(v, ctx):
    rows, n, f = v["components"], round(v["stages"]), round(v["feed_stage"]) - 1
    whole = sum(row["fraction"] for row in rows)
    if abs(whole - 1.0) > 0.005:
        raise value_error(CALC_ID, f"the mole fractions add up to {whole:.4g}, not to 1.", "Check the table.")
    if f >= n:
        raise value_error(
            CALC_ID,
            "the feed stage lies below the last stage.",
            "Stages count from the top, the reboiler is the last one.",
        )
    z = [row["fraction"] / whole for row in rows]
    if sum(zi > 0.0 for zi in z) < 2:
        raise value_error(CALC_ID, "the feed holds a single component.", "There is nothing to separate.")
    size = max(row["volatility"] for row in rows)
    a = [row["volatility"] / size for row in rows]
    if min(a) < 1e-6:
        raise scope_error(
            CALC_ID,
            "the volatilities differ by more than a million.",
            "Leave out the heaviest component; it stays in the bottoms.",
        )
    d, r, q = v["distillate_share"], v["reflux_ratio"], v["feed_quality"]
    low = (r + 1.0) * d - 1.0 + q
    if low <= 0.0 or r * d + q <= 0.0:
        raise scope_error(
            CALC_ID, "no vapour or no liquid is left below the feed.", "Raise the reflux or the distillate."
        )
    up = [(r + 1.0) * d if j <= f else low for j in range(n)]
    down = [r * d if j < f else r * d + q for j in range(n)]
    down[-1] = 1.0 - d
    mean = 1.0 / sum(p * w for p, w in zip(a, z, strict=True))
    base, change = [mean] * n, 1.0
    for _ in range(4000):
        liquid, top = _solve(z, a, base, down, up, f, r / (r + 1.0))
        # All flows are corrected to the wanted distillate.
        log = _shift(z, top, [flow[-1] for flow in liquid], d)
        push = math.exp(log)
        fix = [zi / (t + push * flow[-1]) if zi > 0.0 else 1.0 for zi, t, flow in zip(z, top, liquid, strict=True)]
        x = []
        for j in range(n):
            row = [flow[j] * k for flow, k in zip(liquid, fix, strict=True)]
            x.append([w / sum(row) for w in row])
        new = [1.0 / sum(p * w for p, w in zip(a, row, strict=True)) for row in x]
        change = max(abs(b / c - 1.0) for b, c in zip(new, base, strict=True))
        base = new
        if change < 1e-12 and abs(log) < 1e-10:
            break
    else:
        if change > 1e-8 or abs(log) > 1e-8:
            raise scope_error(
                CALC_ID, "the balances did not settle.", "Change the stages, the reflux or the distillate a little."
            )
    top = [t * k / d for t, k in zip(top, fix, strict=True)]
    rest = [push * flow[-1] * k / (1.0 - d) for flow, k in zip(liquid, fix, strict=True)]
    match = max(abs(p - w) for p, w in zip(x[f], z, strict=True))
    if match > 0.2:
        ctx.warn(
            "feed_stage",
            "The liquid on the feed stage differs much from the feed: another feed stage may separate better.",
        )
    out = {f"distillate_{i}": t for i, t in enumerate(top, 1)}
    out.update({f"bottoms_{i}": t for i, t in enumerate(rest, 1)})
    out.update({f"recovery_{i}": d * t / zi for i, (t, zi) in enumerate(zip(top, z, strict=True), 1) if zi > 0.0})
    out["feed_stage_match"] = match
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Multicomponent distillation tray by tray: products of a given column",
        version="1.0.0",
        summary=(
            "Contents of distillate and bottoms, and of every stage, for a mixture of up to eight components in a "
            "column with given stages, feed stage, reflux ratio and distillate, with constant flows and relative "
            "volatilities."
        ),
        keywords=(
            "tray to tray calculation",
            "multicomponent distillation rating",
            "Lewis-Matheson",
            "Thiele-Geddes",
            "stage by stage calculation multicomponent",
            "逐板计算 多组分",
            "多组分精馏 核算",
            "Lewis-Matheson 法",
            "恒摩尔流 逐板计算",
        ),
        inputs=(
            Param(
                "components",
                "The components of the feed.",
                kind="table",
                min_rows=2,
                max_rows=8,
                fields=(
                    fraction("fraction", "Mole fraction in the feed.", "z_i"),
                    positive("volatility", "Relative volatility, against any one component.", "1", "α_i", hard_max=1e4),
                ),
            ),
            Param(
                "stages", "Ideal stages, the reboiler included.", symbol="N", whole=True, hard_min=2.0, hard_max=100.0
            ),
            Param(
                "feed_stage",
                "Stage of the feed, counted from the top.",
                symbol="N_F",
                whole=True,
                hard_min=1.0,
                hard_max=100.0,
            ),
            positive("reflux_ratio", "Reflux over distillate.", "1", "R", hard_max=1000.0),
            inner_fraction("distillate_share", "Distillate over feed, in moles.", "d"),
            Param(
                "feed_quality",
                "Liquid share of the feed; 1 is boiling liquid, 0 is saturated vapour.",
                symbol="q",
                default=1.0,
                default_reason="boiling liquid",
                hard_min=-1.0,
                hard_max=3.0,
            ),
        ),
        outputs=(
            Output("distillate_1", "Mole fraction of component 1 in the distillate.", "1", "x_D1"),
            Output("distillate_2", "Mole fraction of component 2 in the distillate.", "1", "x_D2"),
            Output("distillate_3", "Mole fraction of component 3 in the distillate.", "1", "x_D3"),
            Output("distillate_4", "Mole fraction of component 4 in the distillate.", "1", "x_D4"),
            Output("distillate_5", "Mole fraction of component 5 in the distillate.", "1", "x_D5"),
            Output("distillate_6", "Mole fraction of component 6 in the distillate.", "1", "x_D6"),
            Output("distillate_7", "Mole fraction of component 7 in the distillate.", "1", "x_D7"),
            Output("distillate_8", "Mole fraction of component 8 in the distillate.", "1", "x_D8"),
            Output("bottoms_1", "Mole fraction of component 1 in the bottoms.", "1", "x_W1"),
            Output("bottoms_2", "Mole fraction of component 2 in the bottoms.", "1", "x_W2"),
            Output("bottoms_3", "Mole fraction of component 3 in the bottoms.", "1", "x_W3"),
            Output("bottoms_4", "Mole fraction of component 4 in the bottoms.", "1", "x_W4"),
            Output("bottoms_5", "Mole fraction of component 5 in the bottoms.", "1", "x_W5"),
            Output("bottoms_6", "Mole fraction of component 6 in the bottoms.", "1", "x_W6"),
            Output("bottoms_7", "Mole fraction of component 7 in the bottoms.", "1", "x_W7"),
            Output("bottoms_8", "Mole fraction of component 8 in the bottoms.", "1", "x_W8"),
            Output("recovery_1", "Part of component 1 that goes to the distillate.", "1", "φ_1"),
            Output("recovery_2", "Part of component 2 that goes to the distillate.", "1", "φ_2"),
            Output("recovery_3", "Part of component 3 that goes to the distillate.", "1", "φ_3"),
            Output("recovery_4", "Part of component 4 that goes to the distillate.", "1", "φ_4"),
            Output("recovery_5", "Part of component 5 that goes to the distillate.", "1", "φ_5"),
            Output("recovery_6", "Part of component 6 that goes to the distillate.", "1", "φ_6"),
            Output("recovery_7", "Part of component 7 that goes to the distillate.", "1", "φ_7"),
            Output("recovery_8", "Part of component 8 that goes to the distillate.", "1", "φ_8"),
            Output(
                "feed_stage_match",
                "Largest difference of a mole fraction between the liquid of the feed stage and the feed.",
                "1",
                "δ_F",
            ),
        ),
        formulas=(
            "for one mole of feed: L = R·d above the feed stage, L = R·d + q from it down",
            "V = (R + 1)·d down to the feed stage, V = (R + 1)·d − 1 + q below it",
            "y_i,j = α_i·x_i,j/Σ_k α_k·x_k,j",
            "V_j+1·y_i,j+1 + L_j−1·x_i,j−1 + z_i·[j = N_F] = V_j·y_i,j + L_j·x_i,j",
            "total condenser: x_Di = y_i,1",
            "φ_i = d·x_Di/z_i",
            "δ_F = max |x_i,NF − z_i|",
        ),
        assumptions=(
            "Constant molar flows and constant relative volatilities; ideal stages.",
            "Total condenser with boiling reflux; the whole feed mixes with the contents of the feed stage.",
        ),
        limitations=(
            "Real stages follow with the tray efficiency, mechanical/S-4010.",
            (
                "With volatilities that change much over the column take means of top and bottom, or a simulation "
                "with real equilibria."
            ),
            "A high reflux cannot make up for a feed stage far from the right place: compare several.",
        ),
        sources=(TRAYS,),
        related=(
            "mechanical/S-4011",
            "mechanical/X-2101",
            "mechanical/X-2012",
            "mechanical/X-2203",
        ),
        formula=_formula,
    )
)
