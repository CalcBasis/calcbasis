"""mechanical/X-7302 — balance of a running column from measured data."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import inner_fraction, own, positive, scope_error

CALC_ID = "mechanical/X-7302"


RECONCILE = own(
    "Weighted least squares with two balances",
    "Lagrange multipliers for the linearized balances, repeated until both close; the limit of the test value is that "
    "of a chi-squared distribution with two degrees of freedom, −2·ln 0.05.",
)
NAMES = ("feed", "distillate", "bottoms", "feed_fraction", "distillate_fraction", "bottoms_fraction")


def _formula(v, ctx):
    raw = [v[name] for name in NAMES]
    spread = [v["flow_uncertainty"] * x for x in raw[:3]]
    spread += [v["content_uncertainty"] * min(x, 1.0 - x) for x in raw[3:]]
    fit = list(raw)
    for _ in range(100):
        f, d, w, z, y, x = fit
        rows = (-1.0, 1.0, 1.0, 0.0, 0.0, 0.0), (-z, y, x, -f, d, w)
        gaps = d + w - f, d * y + w * x - f * z
        # the balances of the measured values, linearized at the last fit
        goal = [
            g + sum(c * (m - n) for c, m, n in zip(row, raw, fit, strict=True))
            for g, row in zip(gaps, rows, strict=True)
        ]
        a, b, c = (
            sum(p * q * s * s for p, q, s in zip(one, other, spread, strict=True))
            for one, other in ((rows[0], rows[0]), (rows[0], rows[1]), (rows[1], rows[1]))
        )
        whole = a * c - b * b
        first, second = (c * goal[0] - b * goal[1]) / whole, (a * goal[1] - b * goal[0]) / whole
        new = [m - s * s * (p * first + q * second) for m, s, p, q in zip(raw, spread, rows[0], rows[1], strict=True)]
        done = max(abs(m - n) / s for m, n, s in zip(new, fit, spread, strict=True)) < 1e-11
        fit = new
        if not (min(fit) > 0.0 and max(fit[3:]) < 1.0):
            raise scope_error(CALC_ID, "the data are too far from any balance.", "Check units and streams.")
        if done:
            break
    else:
        raise scope_error(CALC_ID, "the data are too far from any balance.", "Check units and streams.")
    moves = [(m - n) / s for m, n, s in zip(fit, raw, spread, strict=True)]
    test = sum(k * k for k in moves)
    sizes = [abs(k) for k in moves]
    if test > 5.99:
        ctx.warn("gross_error", "The errors are too large for chance: one value is wrong or a stream is missing.")
    f, d, w, z, y, x = raw
    return {
        "total_error": (d + w - f) / f,
        "component_error": (d * y + w * x - f * z) / (f * z),
        **{f"fitted_{name}": value for name, value in zip(NAMES, fit, strict=True)},
        "test_value": test,
        "largest_change": max(sizes),
        "suspect": sizes.index(max(sizes)) + 1,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Column test: measured flows and contents fitted to the balances",
        version="1.0.0",
        summary=(
            "Corrects the measured flows and contents of a running column so that both balances close with the "
            "least change, each value moved according to its uncertainty, and shows if one of them is likely "
            "wrong."
        ),
        keywords=(
            "data reconciliation distillation",
            "column mass balance closure",
            "measurement error column test",
            "weighted least squares balance",
            "gross error detection",
            "精馏塔 物料平衡校正",
            "数据校正",
            "物料平衡 误差",
            "流量计 误差 判断",
            "塔标定 数据处理",
        ),
        inputs=(
            positive("feed", "Feed as measured.", "kmol/h", "F"),
            positive("distillate", "Distillate as measured.", "kmol/h", "D"),
            positive("bottoms", "Bottoms as measured.", "kmol/h", "W"),
            inner_fraction("feed_fraction", "Component in the feed as measured.", "z_F"),
            inner_fraction("distillate_fraction", "Component in the distillate as measured.", "x_D"),
            inner_fraction("bottoms_fraction", "Component in the bottoms as measured.", "x_W"),
            Param(
                "flow_uncertainty",
                "Standard uncertainty of each flow over its value.",
                symbol="u_Q",
                default=0.02,
                default_reason="a common flow meter",
                hard_min=1e-6,
                hard_max=0.5,
            ),
            Param(
                "content_uncertainty",
                "Standard uncertainty of each content over its distance to the nearer of 0 and 1.",
                symbol="u_x",
                default=0.02,
                default_reason="a common analysis",
                hard_min=1e-6,
                hard_max=0.5,
            ),
        ),
        outputs=(
            Output("total_error", "Products less feed over feed, as measured.", "1", "e_F"),
            Output("component_error", "The same for the component.", "1", "e_C"),
            Output("fitted_feed", "Feed after the fit.", "kmol/h", "F_f"),
            Output("fitted_distillate", "Distillate after the fit.", "kmol/h", "D_f"),
            Output("fitted_bottoms", "Bottoms after the fit.", "kmol/h", "W_f"),
            Output("fitted_feed_fraction", "Content of the feed after the fit.", "1", "z_f"),
            Output("fitted_distillate_fraction", "Content of the distillate after the fit.", "1", "x_f"),
            Output("fitted_bottoms_fraction", "Content of the bottoms after the fit.", "1", "x_b"),
            Output("test_value", "Sum of the squares of all changes over their uncertainties.", "1", "χ"),
            Output("largest_change", "Largest change over its uncertainty.", "1", "r_m"),
            Output("suspect", "Value with the largest change: 1 F, 2 D, 3 W, 4 z_F, 5 x_D, 6 x_W.", "1", "k_m"),
        ),
        formulas=(
            "e_F = (D + W − F)/F",
            "e_C = (D·x_D + W·x_W − F·z_F)/(F·z_F)",
            "least χ = Σ [(v_f − v)/u]² over the six values v",
            "with F_f = D_f + W_f and F_f·z_f = D_f·x_f + W_f·x_b",
            "u = u_Q·v for a flow, u_x·min(v, 1 − v) for a content",
            "r_m = max |v_f − v|/u",
        ),
        assumptions=(
            "The column runs steadily, and the errors are random and do not depend on each other.",
            "Both limits are met by repeated linear fits.",
        ),
        limitations=(
            "χ above 5.99 happens by chance in one of twenty sound tests: then look for a wrong value or a leak.",
            "The suspect is a hint, not a proof: with two balances several values can explain the same error.",
            "Fitted contents of nearly pure products hardly change.",
        ),
        sources=(RECONCILE,),
        related=(
            "mechanical/X-2001",
            "mechanical/X-3208",
            "mechanical/X-7206",
            "mechanical/X-7301",
        ),
        formula=_formula,
    )
)
