"""mechanical/X-7106 — intermediate reboiler or condenser."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import ZERO, inner_fraction, own, positive, scope_error, temperature, value_error
from ._stages import liquid, minimum_reflux, vapor

CALC_ID = "mechanical/X-7106"


PINCH = own(
    "Least flow between an exchanger and the end of the column",
    "The operating line of the end section may at most touch the equilibrium curve at the level of the exchanger.",
)


def _formula(v, ctx):
    a, r, q, level = v["relative_volatility"], v["reflux_ratio"], v["feed_quality"], v["level"]
    feed, top, bottom = v["feed_fraction"], v["distillate_fraction"], v["bottoms_fraction"]
    if not bottom < feed < top:
        raise value_error(CALC_ID, "the feed must lie between bottoms and distillate.", "Check the contents.")
    if r <= minimum_reflux(CALC_ID, a, feed, top, q):
        raise scope_error(CALC_ID, "the reflux is not above the least one.", "Raise the reflux.")
    d = (feed - bottom) / (top - bottom)
    x = (feed * (r + 1.0) - (1.0 - q) * top) / (r + q)
    if v["exchanger"] == "reboiler":
        if not bottom < level < x:
            raise scope_error(CALC_ID, f"a reboiler belongs between {bottom:.4g} and {x:.4g}.", "Move it.")
        whole = (r + 1.0) * d - (1.0 - q)
        least = v["margin"] * (1.0 - d) * (level - bottom) / (vapor(a, level) - level)
    else:
        y = (r * x + top) / (r + 1.0)
        if not y < level < top:
            raise scope_error(CALC_ID, f"a condenser belongs between {y:.4g} and {top:.4g}.", "Move it.")
        whole = (r + 1.0) * d
        least = d * (1.0 + v["margin"] * (top - level) / (level - liquid(a, level)))
    share = 1.0 - least / whole
    if share <= 0.0:
        raise scope_error(CALC_ID, "at this level no heat can be moved.", "Move it towards the end of the column.")
    cold = v["ambient_temperature"] + ZERO
    end, new = (1.0 - cold / (v[name] + ZERO) for name in ("end_temperature", "level_temperature"))
    if abs(end) < 1e-6:
        raise scope_error(CALC_ID, "heat at ambient temperature has no exergy.", "Check the temperatures.")
    return {
        "vapor_per_feed": whole,
        "least_end_vapor": least,
        "movable_share": share,
        "exergy_end": end,
        "exergy_level": new,
        "exergy_change": share * (new / end - 1.0),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Intermediate reboiler or condenser: heat that can move and exergy saved",
        version="1.0.0",
        summary=(
            "Largest part of the reboiler heat that can be given at a lower temperature further up the column, or "
            "of the condenser heat that can be taken off warmer further down, without losing the separation."
        ),
        keywords=(
            "intermediate reboiler",
            "side reboiler duty",
            "intercondenser column",
            "interreboiler exergy saving",
            "中间再沸器",
            "中间冷凝器",
            "侧线再沸器 热负荷",
            "精馏塔 中间换热 节能",
        ),
        inputs=(
            Param("exchanger", "Kind of exchanger.", kind="choice", choices=("reboiler", "condenser")),
            Param(
                "relative_volatility",
                "Relative volatility of the light component, constant.",
                symbol="α",
                hard_min=1.0,
                hard_min_exclusive=True,
                hard_max=1000.0,
            ),
            inner_fraction("feed_fraction", "Mole fraction of the light component in the feed.", "x_F"),
            inner_fraction("distillate_fraction", "Mole fraction of the light component in the distillate.", "x_D"),
            inner_fraction("bottoms_fraction", "Mole fraction of the light component in the bottoms.", "x_W"),
            positive("reflux_ratio", "Reflux over distillate without the exchanger.", "1", "R", hard_max=1e5),
            Param(
                "feed_quality",
                "Liquid share of the feed.",
                symbol="q",
                default=1.0,
                default_reason="boiling liquid",
                hard_min=0.0,
                hard_max=1.0,
            ),
            inner_fraction(
                "level",
                "Where the exchanger sits: light component in the liquid there for a reboiler, in the vapour there for a condenser.",
                "x_I",
            ),
            Param(
                "margin",
                "Flow between the exchanger and the end of the column over the least one.",
                symbol="f_M",
                default=1.2,
                default_reason="a value to start with",
                hard_min=1.0,
                hard_max=10.0,
            ),
            temperature("end_temperature", "Temperature of the main reboiler or condenser.", "t_E"),
            temperature("level_temperature", "Temperature at the exchanger.", "t_I"),
            temperature(
                "ambient_temperature",
                "Temperature of the surroundings.",
                "t_0",
                default=25.0,
                default_reason="usual reference",
            ),
        ),
        outputs=(
            Output("vapor_per_feed", "Vapour of the main exchanger without the new one, over the feed.", "1", "v_F"),
            Output(
                "least_end_vapor", "Least vapour at the end of the column with the new one, over the feed.", "1", "v_m"
            ),
            Output("movable_share", "Part of the heat that the new exchanger can take over.", "1", "s_Q"),
            Output("exergy_end", "Exergy of the heat at the main exchanger over the heat.", "1", "e_E"),
            Output("exergy_level", "The same at the new exchanger.", "1", "e_I"),
            Output(
                "exergy_change", "Exergy of the heat with the new exchanger over that without it, less 1.", "1", "r_e"
            ),
        ),
        formulas=(
            "D/F = (x_F − x_W)/(x_D − x_W), W/F = 1 − D/F",
            "reboiler: v_F = (R + 1)·D/F − (1 − q); condenser: v_F = (R + 1)·D/F",
            "reboiler: v_m = W/F·(x_I − x_W)/(y_I − x_I), y_I = α·x_I/[1 + (α − 1)·x_I]",
            "condenser: v_m = D/F·[1 + f_M·(x_D − x_I)/(x_I − x_e)]/f_M, x_e = x_I/[α − (α − 1)·x_I]",
            "s_Q = 1 − f_M·v_m/v_F",
            "e = 1 − T_0/T at t_E and t_I",
            "r_e = s_Q·(e_I/e_E − 1)",
        ),
        assumptions=(
            "Constant relative volatility and constant molar flows, so heat goes with vapour.",
            "Between the exchanger and the feed the flows stay as they were.",
        ),
        limitations=(
            "The part of the column at the end needs more stages, because it has less vapour and liquid.",
            (
                "For a condenser below ambient temperature the exergy is work: a smaller amount means less "
                "refrigeration."
            ),
            "It pays only if waste heat or cheaper steam is there at the level.",
        ),
        sources=(PINCH,),
        related=(
            "mechanical/X-2010",
            "mechanical/X-7001",
            "mechanical/X-7101",
            "mechanical/X-7104",
            "mechanical/X-7107",
        ),
        formula=_formula,
    )
)
