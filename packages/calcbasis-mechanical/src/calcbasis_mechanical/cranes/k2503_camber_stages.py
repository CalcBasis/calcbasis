"""mechanical/K-2503 — camber of a girder from cutting the webs to the loaded crane."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GRAVITY, STATICS, optional_zero, positive

CALC_ID = "mechanical/K-2503"


def _formula(v, ctx):
    span, bend = v["span"], v["elastic_modulus"] * v["inertia"] * 0.01  # m, kN·m²
    own = 5.0 * v["line_mass"] / 1000.0 * GRAVITY * span**4 / (384.0 * bend) * 1000.0
    point = GRAVITY * span**3 / (48.0 * bend) * 1000.0  # mm for each tonne at midspan
    weld = v["weld_force"] * v["weld_lever"] * span**2 / (8.0 * bend)
    trolley, load = point * v["trolley_mass"], point * v["load_mass"]
    shop = v["cut_camber"] + weld
    empty = shop - own
    ready = empty - trolley
    loaded = ready - load
    place = v["position"] if v["position"] is not None else 0.25 * span
    if place > span:
        raise CalcError("invalid_value", f"{CALC_ID}: the place lies outside the span.", hint="Lower position.")
    share = place / span
    curve = 4.0 * share * (1.0 - share)
    line = 16.0 * share * (1.0 - 2.0 * share**2 + share**3) / 5.0
    out = {
        "shop_camber": shop,
        "empty_camber": empty,
        "trolley_camber": ready,
        "loaded_camber": loaded,
        "weld_change": weld,
        "own_deflection": own,
        "trolley_deflection": trolley,
        "load_deflection": load,
        "place_cut": curve * v["cut_camber"],
        "place_empty": curve * shop - line * own,
    }
    if v["target_camber"] is not None:
        out["needed_cut"] = v["target_camber"] + own - weld
    if empty < 0.0:
        ctx.warn("sags_empty", "The girder sags below the level line before the trolley is on it.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Girder camber from cutting to full load",
        version="1.0.0",
        summary="Camber of a crane girder at each step: webs as cut, after welding, on its supports, with the trolley and with the load, and the camber to cut for a wanted value.",
        keywords=(
            "camber of web plates before welding crane girder",
            "how much camber to cut into the webs",
            "weld shrinkage bends crane girder",
            "camber loss from own weight girder",
            "主梁 腹板 下料 拱度",
            "焊接 收缩 上拱 变化",
            "主梁 预拱度 自重 下挠",
            "起重机 主梁 拱度 各阶段",
        ),
        inputs=(
            positive("span", "Span of the girder.", "m", "l"),
            positive("inertia", "Second moment of area of the girder about its level axis.", "cm**4", "I"),
            positive("line_mass", "Mass of the girder for each metre.", "kg/m", "q"),
            optional_zero("cut_camber", "Camber at midspan as the webs are cut.", "mm", "c_1", "straight webs"),
            optional_zero(
                "weld_force",
                "Shrinking force of the long welds, all together, after your own measurements.",
                "kN",
                "T",
                "no shrinkage given",
            ),
            Param(
                "weld_lever",
                "Distance of this force below the neutral axis. Negative if the welds pull above it.",
                unit="mm",
                symbol="e",
                default=0.0,
                default_reason="welds even around the axis",
            ),
            optional_zero(
                "trolley_mass", "Mass of the trolley on this girder, at midspan.", "t", "m_t", "no trolley given"
            ),
            optional_zero("load_mass", "Load on this girder, at midspan.", "t", "m_Q", "no load given"),
            positive(
                "target_camber",
                "Wanted camber of the finished girder on its supports, without trolley.",
                "mm",
                "c_t",
                required=False,
            ),
            Param(
                "position",
                "Distance from a support for the camber at one more place. Without it the quarter point is used.",
                unit="m",
                symbol="x",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus.",
                unit="GPa",
                symbol="E",
                default=210.0,
                default_reason="structural steel",
                hard_min=1.0,
                hard_max=400.0,
            ),
        ),
        outputs=(
            Output("needed_cut", "Camber to cut for the wanted value.", "mm", "c_n"),
            Output("shop_camber", "Camber after welding, without own weight.", "mm", "c_2"),
            Output("empty_camber", "Camber on the supports.", "mm", "c_3"),
            Output("trolley_camber", "Camber with the trolley at midspan.", "mm", "c_4"),
            Output("loaded_camber", "Camber with trolley and load. Negative: below the level line.", "mm", "c_5"),
            Output("weld_change", "Change of the camber from welding.", "mm", "δ_w"),
            Output("own_deflection", "Deflection from the own mass.", "mm", "δ_G"),
            Output("trolley_deflection", "Deflection from the trolley.", "mm", "δ_t"),
            Output("load_deflection", "Deflection from the load.", "mm", "δ_Q"),
            Output("place_cut", "Camber as cut at the distance x.", "mm", "c_x1"),
            Output("place_empty", "Camber on the supports at the distance x.", "mm", "c_x3"),
        ),
        formulas=(
            "δ_G = 5·q·g·l⁴/(384·E·I), δ_t = m_t·g·l³/(48·E·I), δ_Q = m_Q·g·l³/(48·E·I)",
            "δ_w = T·e·l²/(8·E·I)",
            "c_2 = c_1 + δ_w, c_3 = c_2 − δ_G, c_4 = c_3 − δ_t, c_5 = c_4 − δ_Q",
            "c_n = c_t + δ_G − δ_w",
            "ξ = x/l, c_x1 = 4·ξ·(1 − ξ)·c_1, c_x3 = 4·ξ·(1 − ξ)·c_2 − 16·ξ·(1 − 2·ξ² + ξ³)·δ_G/5",
        ),
        assumptions=(
            "The girder rests freely on two supports and has the same section over its length.",
            "The webs are cut to a parabola.",
            "The long welds run over the whole length, so their shrinking force bends the girder evenly.",
            "Trolley and load act as one force at midspan.",
        ),
        limitations=(
            "The shrinking force depends on weld size, heat and order of welding. Find it from girders that you built: measure the change of camber and solve for T.",
            "Welds of diaphragms and short stiffeners also change the camber. Put their effect into the measured value.",
            "Heat straightening and the relief of weld stress in the first months are left out.",
            "The deflection limit and the camber that a code asks for are on the page for deflection and camber.",
        ),
        sources=(STATICS,),
        related=(
            "mechanical/K-2501",
            "mechanical/K-3410",
            "mechanical/K-8209",
            "mechanical/K-2309",
        ),
        formula=_formula,
    )
)
