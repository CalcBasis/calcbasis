"""mechanical/M-3501 — life and static safety of linear guides and linear ball bearings."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._bearing import EXPONENT
from ._drive import positive
from ._linear import FACTORS, STROKES, THK_LIFE, hours, short_stroke
from ._strength import optional

CALC_ID = "mechanical/M-3501"


def _formula(v, ctx):
    kind = v["bearing_type"]
    p = EXPONENT[kind]
    base = v["rating_distance"] if v["rating_distance"] is not None else (50.0 if kind == "ball" else 100.0)
    if base not in (50.0, 100.0):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: rating_distance is {base:g} km.",
            hint="Catalogues rate linear guides for 50 km or 100 km; give the one that belongs to the load rating.",
        )
    share = v["hardness_factor"] * v["temperature_factor"] * v["contact_factor"] / v["load_factor"]
    rating, load = v["dynamic_load_rating"], v["load"]
    life = base * (share * rating / load) ** p
    out = {
        "life": life,
        "basic_life": base * (rating / load) ** p,
        "combined_factor": share,
        "load_ratio": rating / load,
        "rating_other_distance": rating * (base / (150.0 - base)) ** (1.0 / p),
    }
    out.update(hours(CALC_ID, v, life))
    if v["wanted_life"] is not None:
        out["required_load_rating"] = load / share * (v["wanted_life"] / base) ** (1.0 / p)
        if life < v["wanted_life"] * (1.0 - 1e-9):
            ctx.warn("life_too_short", f"The life of {life:.4g} km is below the {v['wanted_life']:g} km wanted.")
    if v["static_load_rating"] is not None:
        top = v["largest_load"] if v["largest_load"] is not None else load
        still = v["hardness_factor"] * v["temperature_factor"] * v["contact_factor"] * v["static_load_rating"] / top
        out["static_safety"] = still
        if still < v["required_static_safety"] * (1.0 - 1e-9):
            ctx.warn(
                "static_safety", "The static safety is below the wanted one; the balls can press marks into the rail."
            )
    short_stroke(ctx, v)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Linear guide life and static safety",
        version="1.0.0",
        summary="Life in kilometres and hours of a linear guide, linear ball bearing or roller guide from its load rating and the load, with the "
        "factors for vibration, temperature, hardness and carriages side by side, and its static safety.",
        keywords=(
            "linear guide life",
            "linear bearing life",
            "linear rail life",
            "LM guide nominal life",
            "linear guide static safety factor",
            "ISO 14728",
            "直线导轨寿命",
            "直线轴承寿命",
            "线性导轨寿命",
            "滑块寿命",
            "导轨静载安全系数",
        ),
        inputs=(
            Param(
                "bearing_type",
                "ball: balls between rail and carriage (exponent 3). roller: rollers (exponent 10/3).",
                kind="choice",
                choices=("ball", "roller"),
            ),
            positive("dynamic_load_rating", "Dynamic load rating of the carriage.", "kN", "C"),
            positive("load", "Load of the carriage, the mean one if it changes.", "kN", "P"),
            optional(
                "rating_distance",
                "Distance that belongs to the load rating, 50 or 100 km. Left out: 50 km for balls, 100 km for rollers.",
                "km",
                "L_0",
            ),
            *FACTORS,
            *STROKES,
            optional("wanted_life", "Wanted life as a distance.", "km", "L_w"),
            optional("static_load_rating", "Static load rating of the carriage.", "kN", "C_0"),
            optional(
                "largest_load",
                "Largest load, also at rest or in a crash. Left out, the load above is used.",
                "kN",
                "P_max",
            ),
            Param(
                "required_static_safety",
                "Wanted static safety.",
                symbol="S_req",
                default=1.0,
                default_reason="static load rating just reached",
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("life", "Distance that 90 % of the carriages reach.", "km", "L"),
            Output("life_hours", "The same in hours.", "h", "L_h"),
            Output("static_safety", "Static load rating over largest load, with the factors.", "1", "S_0"),
            Output("required_load_rating", "Dynamic load rating needed for the wanted life.", "kN", "C_req"),
            Output("basic_life", "Life without the factors.", "km", "L_10"),
            Output("rating_other_distance", "Load rating changed to the other distance, 100 km or 50 km.", "kN", "C'"),
            Output("mean_speed", "Mean speed of the carriage.", "m/min", "v_m"),
            Output("combined_factor", "All factors together.", "1", "f"),
            Output("load_ratio", "Load rating over load.", "1", "C/P"),
        ),
        formulas=(
            "f = f_H·f_T·f_C/f_W",
            "L = L_0·(f·C/P)^p, p = 3 (balls), 10/3 (rollers), L_10 = L_0·(C/P)^p",
            "v_m = 2·s·n, L_h = 1000·L/(60·v_m)",
            "C_req = P/f·(L_w/L_0)^(1/p), C' = C·(L_0/L_0')^(1/p)",
            "S_0 = f_H·f_T·f_C·C_0/P_max",
        ),
        assumptions=(
            "The life is reached by 90 % of a large number of equal carriages before the raceways flake.",
            "The load rating holds for the direction of the load; otherwise use the equivalent load of the maker.",
        ),
        limitations=(
            "With strokes shorter than about twice the carriage the formula does not hold; wear can come first.",
            "Lack of grease, dirt and a warped base are the usual causes of early failure and are not in the formula.",
            "ISO 14728-1 and -2 were not read; the formulas are those of a maker who refers to them.",
        ),
        sources=(THK_LIFE,),
        related=("mechanical/M-3503", "mechanical/M-3106", "mechanical/M-3507", "mechanical/M-3101"),
        formula=_formula,
    )
)
