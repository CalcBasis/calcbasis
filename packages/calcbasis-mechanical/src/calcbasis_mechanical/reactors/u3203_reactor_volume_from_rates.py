"""mechanical/U-3203 — reactor volumes from a table of rates."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import DESIGN_EQUATIONS, RULE, curve_integral, fraction, own, positive, rising, scope_error

CALC_ID = "mechanical/U-3203"


def _formula(v, ctx):
    x = [r["conversion"] for r in v["rates"]]
    rising(CALC_ID, x, "the conversion")
    f, y = v["molar_flow"], [1.0 / r["rate"] for r in v["rates"]]
    pieces = [f * curve_integral(x[i:], y[i:], v["rule"]) for i in range(len(x))]
    lines = f * curve_integral(x, y, "trapezoid")
    if min(pieces[:-1]) <= 0.0:
        raise scope_error(CALC_ID, "the parabolas do not fit the points.", "Set rule to trapezoid.")
    if abs(pieces[0] - lines) > 0.05 * lines:
        ctx.warn("coarse_table", "The two rules differ by more than 5 %. Add points where the rate changes fast.")
    tanks = [f * (a - x[0]) * b for a, b in zip(x, y, strict=True)]
    best = min(range(len(x)), key=lambda i: tanks[i] + pieces[i])
    return {
        "plug_flow_volume": pieces[0],
        "stirred_tank_volume": tanks[-1],
        "volume_ratio": tanks[-1] / pieces[0],
        "combined_volume": tanks[best] + pieces[best],
        "combined_tank_volume": tanks[best],
        "split_conversion": x[best],
        "plug_flow_lines": lines,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Reactor volume from a table of rates: tubular, stirred tank or both",
        version="1.0.0",
        summary=(
            "Volumes of a tubular reactor and of a stirred tank from measured rates over the conversion "
            "(Levenspiel plot), and the best split into a stirred tank followed by a tubular reactor."
        ),
        keywords=(
            "Levenspiel plot",
            "reactor volume from rate data",
            "PFR versus CSTR volume",
            "stirred tank followed by plug flow",
            "reactor sizing numerical",
            "列文斯比尔图",
            "反应器体积比较",
            "连续釜与管式反应器比较",
            "速率数据求体积",
            "釜加管串联",
        ),
        inputs=(
            positive("molar_flow", "Flow of A in the feed, at conversion 0.", "mol/min", "F_A0"),
            Param(
                "rates",
                "Rate of A at rising conversions, from the inlet to the outlet.",
                kind="table",
                min_rows=2,
                max_rows=100,
                fields=(
                    fraction("conversion", "Conversion of A.", "X_i"),
                    positive("rate", "Rate of A at this conversion.", "mol/(L*min)", "r_i"),
                ),
            ),
            RULE,
        ),
        outputs=(
            Output("plug_flow_volume", "Volume of an ideal tubular reactor.", "L", "V_p"),
            Output("stirred_tank_volume", "Volume of one stirred tank.", "L", "V_t"),
            Output("volume_ratio", "Volume of the tank over that of the tubular reactor.", "1", "R_V"),
            Output("combined_volume", "Smallest volume of a stirred tank followed by a tubular reactor.", "L", "V_c"),
            Output("combined_tank_volume", "Stirred tank of this combination; 0 if it does not pay.", "L", "V_ct"),
            Output("split_conversion", "Conversion between the two.", "1", "X_s"),
            Output("plug_flow_lines", "Tubular reactor with straight lines between the points of 1/r.", "L", "V_s"),
        ),
        formulas=(
            "V_p = F_A0·∫dX/r from X_1 to X_N",
            "V_t = F_A0·(X_N − X_1)/r_N, R_V = V_t/V_p",
            "V_c = min over i of F_A0·[(X_i − X_1)/r_i + ∫dX/r from X_i to X_N]",
            "X_s = X_i of this minimum, V_ct = F_A0·(X_s − X_1)/r_s",
        ),
        assumptions=(
            ("The rate depends only on the conversion, as it does at constant temperature or in an adiabatic reactor."),
        ),
        limitations=(
            "The split is only looked for at the points of the table.",
            (
                "A tubular reactor with cooling takes another path of temperature than a stirred tank, so its rates "
                "differ at the same conversion."
            ),
        ),
        sources=(
            DESIGN_EQUATIONS,
            own(
                "Numerical integration",
                "The rule of Simpson for points with any spacing, derived from the parabola through three points.",
            ),
        ),
        related=(
            "mechanical/U-3002",
            "mechanical/U-3101",
            "mechanical/U-3201",
        ),
        formula=_formula,
    )
)
