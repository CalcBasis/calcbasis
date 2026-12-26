"""mechanical/X-7203 — steady gains and relative gain of two-point control."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._response import SKOGESTAD, STATE, Column, column_inputs

CALC_ID = "mechanical/X-7203"


def _formula(v, ctx):
    column = Column(CALC_ID, v)
    (up, top_l), (more, top_v) = column.changes()
    bottom_l, bottom_v = up[0], more[0]
    top, reflux = column.top, column.reflux
    gain = 1.0 / (1.0 - top_v * bottom_l / (top_l * bottom_v))
    # A fixed distillate ties the reflux to the boilup: more boilup returns as reflux
    other = 1.0 / (1.0 - (top_l + top_v) * bottom_l / (top_l * (bottom_l + bottom_v)))
    impurity = (1.0 - column.xd) * top + column.xb * (1.0 - top)
    if gain > 10.0:
        ctx.warn(
            "strong_interaction",
            "With reflux and boilup the two loops disturb each other strongly; control one end, or use another configuration.",
        )
    return {
        "relative_gain": gain,
        "relative_gain_dv": other,
        "top_reflux": top_l,
        "top_boilup": top_v,
        "bottom_reflux": bottom_l,
        "bottom_boilup": bottom_v,
        "estimate": 2.0 / column.n * reflux * (reflux + 1.0) / impurity,
        "reflux_over_feed": reflux,
        "boilup_over_feed": column.boilup,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Gains and relative gain array of a column with both products under control (RGA)",
        version="1.0.0",
        summary=(
            "How much the two product compositions change with reflux and boilup in the steady state, and the "
            "relative gain that shows how strongly the two control loops disturb each other in the LV and the DV "
            "configuration."
        ),
        keywords=(
            "relative gain array distillation",
            "RGA LV configuration",
            "two-point composition control",
            "steady state gains column",
            "control loop interaction distillation",
            "相对增益 精馏塔",
            "RGA 精馏",
            "两端组成控制",
            "LV 控制方案",
            "稳态增益 精馏",
            "控制回路 耦合",
        ),
        inputs=(*column_inputs(),),
        outputs=(
            Output("relative_gain", "Relative gain with reflux and boilup (LV).", "1", "λ_LV"),
            Output("relative_gain_dv", "Relative gain with distillate and boilup (DV).", "1", "λ_DV"),
            Output(
                "top_reflux",
                "Change of the distillate fraction with the reflux over the feed, boilup fixed.",
                "1",
                "g_11",
            ),
            Output("top_boilup", "The same with the boilup over the feed, reflux fixed.", "1", "g_12"),
            Output("bottom_reflux", "Change of the bottoms fraction with the reflux over the feed.", "1", "g_21"),
            Output("bottom_boilup", "The same with the boilup over the feed.", "1", "g_22"),
            Output("estimate", "Relative gain (LV) from the shortcut formula.", "1", "λ_s"),
            Output("reflux_over_feed", "Reflux over the feed.", "1", "l_F"),
            Output("boilup_over_feed", "Boilup over the feed.", "1", "v_F"),
        ),
        formulas=(
            "g_11 = Δx_D/Δl_F, g_21 = Δx_B/Δl_F at fixed v_F",
            "g_12 = Δx_D/Δv_F, g_22 = Δx_B/Δv_F at fixed l_F",
            "λ_LV = 1/[1 − g_12·g_21/(g_11·g_22)]",
            "λ_DV = 1/[1 − (g_11 + g_12)·g_21/(g_11·(g_21 + g_22))]",
            "λ_s = 2/N·l_F·(l_F + 1)/[(1 − x_D)·D/F + x_B·B/F]",
        ),
        assumptions=(
            "Total condenser; the levels are held by the flows that are not named in the configuration.",
            "Constant molar flows and relative volatility; small changes around the given products.",
        ),
        limitations=(
            (
                "The relative gain holds in the steady state. For quick changes the liquid lag of the trays separates "
                "the two loops, see mechanical/X-7201."
            ),
            (
                "A large relative gain warns of a plant that is sensitive to errors in the ratio of the inputs; it "
                "does not rule out control of both ends."
            ),
        ),
        sources=(
            SKOGESTAD,
            STATE,
        ),
        related=(
            "mechanical/X-7202",
            "mechanical/X-7201",
            "mechanical/X-7204",
            "mechanical/X-7206",
        ),
        formula=_formula,
    )
)
