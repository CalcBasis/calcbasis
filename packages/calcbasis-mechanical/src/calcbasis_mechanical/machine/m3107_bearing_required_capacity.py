"""mechanical/M-3107 — dynamic load rating a rolling bearing needs for a required life."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._bearing import (
    BEARING_TYPE,
    EQUIVALENT_LOAD,
    EXPONENT,
    WEIBULL_SLOPE,
    heavy_load_warning,
    iso_281,
    life_hours,
    positive,
    reliability_factor,
)

CALC_ID = "mechanical/M-3107"


def _formula(v, ctx):
    p = EXPONENT[v["bearing_type"]]
    hours, revolutions, speed = v["required_hours"], v["required_revolutions"], v["speed"]
    if (hours is None) == (revolutions is None):
        raise CalcError(
            "missing_input" if hours is None else "invalid_value",
            f"{CALC_ID}: give either required_hours or required_revolutions, "
            + ("neither was given." if hours is None else "not both."),
            hint="Hours need the speed as well.",
        )
    if hours is not None:
        if speed is None:
            raise CalcError("missing_input", f"{CALC_ID}: required_hours needs the speed.", hint="Give the speed.")
        revolutions = hours * 60.0 * speed / 1e6
    factor = reliability_factor(v["reliability"])
    basic = revolutions / factor
    load = v["equivalent_load"]
    needed = load * basic ** (1.0 / p)
    out = {
        "required_load_rating": needed,
        "required_load_ratio": needed / load,
        "required_basic_life": basic,
        "reliability_factor": factor,
    }
    if needed < 2.0 * load:
        ctx.warn(
            "heavy_load",
            "A bearing with just this load rating would run above 50 % of it, where the life formula may not "
            "hold. Choose a rating of at least twice the load or ask the bearing maker.",
        )
    rating = v["dynamic_load_rating"]
    if rating is not None:
        life = factor * (rating / load) ** p
        out["life_at_reliability"] = life
        out["life_ratio"] = life / revolutions
        if speed is not None:
            out["life_hours_at_reliability"] = life_hours(life, speed)
        if life < revolutions * (1.0 - 1e-9):
            ctx.warn(
                "life_too_short",
                f"The chosen bearing (C = {rating:g} kN) reaches {life / revolutions * 100:.0f} % of the required "
                f"life; it needs C of at least {needed:.4g} kN.",
            )
        if needed >= 2.0 * load:
            heavy_load_warning(ctx, load, rating)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rolling bearing selection: dynamic load rating for a required life",
        version="1.0.0",
        summary=(
            "Dynamic load rating C a ball or roller bearing needs to reach a required life in hours or "
            "revolutions under a given equivalent load, at 90 % or a higher reliability. With the C of a "
            "catalogue bearing it also gives the life that bearing reaches."
        ),
        keywords=(
            "bearing selection",
            "required dynamic load rating",
            "bearing sizing",
            "reliability factor a1",
            "ISO 281",
            "L10h",
            "rolling bearing",
            "轴承选型",
            "所需额定动载荷",
            "轴承寿命",
            "可靠度系数 a1",
            "滚动轴承",
        ),
        inputs=(
            BEARING_TYPE,
            EQUIVALENT_LOAD,
            positive("required_hours", "Required life in operating hours. Give this or revolutions.", "h", "L_h"),
            positive(
                "required_revolutions",
                "Required life in million revolutions (1 = 10⁶ revolutions). Give this or hours.",
                "1",
                "L_req",
            ),
            positive("speed", "Speed of rotation; needed with required_hours.", "rpm", "n"),
            Param(
                "reliability",
                "Share of bearings that must reach the life, in percent.",
                unit="percent",
                symbol="S",
                default=90.0,
                default_reason="basic rating life is defined for 90 %",
                hard_min=90.0,
                hard_max=99.0,
                range_reason="the table of reliability factors runs from 90 to 99 %",
            ),
            positive("dynamic_load_rating", "Load rating C of a chosen bearing, to check it (optional).", "kN", "C"),
        ),
        outputs=(
            Output("required_load_rating", "Dynamic load rating needed.", "kN", "C_req"),
            Output("required_load_ratio", "Load rating needed over the load.", "1", "C_req/P"),
            Output("life_hours_at_reliability", "Life of the chosen bearing in hours.", "h", "L_nh"),
            Output("life_at_reliability", "Life of the chosen bearing in million revolutions.", "1", "L_n"),
            Output("life_ratio", "Life of the chosen bearing over the required life.", "1", "L_n/L_req"),
            Output("required_basic_life", "Basic rating life needed, million revolutions.", "1", "L_10"),
            Output("reliability_factor", "Life adjustment factor for reliability.", "1", "a_1"),
        ),
        formulas=(
            "L_req = 60·n·L_h/10⁶",
            f"a_1 = [ln(100/S)/ln(100/90)]^(1/e), e = {WEIBULL_SLOPE:g}",
            "L_10 = L_req/a_1",
            "C_req = P·L_10^(1/p), p = 3 (ball), 10/3 (roller)",
            "L_n = a_1·(C/P)^p",
        ),
        assumptions=(
            "Constant load and speed; for a load spectrum use P_m and n_m of mechanical/M-3106.",
            "Conventional material, lubrication and cleanliness (no further life modification).",
        ),
        limitations=(
            "The reliability factors are those of ISO 281:1990; the 2007 edition revised them.",
            "Check the static load rating, the limiting speed and the minimum load of the bearing as well.",
        ),
        sources=(
            iso_281(
                "5.3, 7.3; amendment 2, table 1 and equation (A.1)",
                "Life equations and a_1 = [ln(100/S)/ln(100/90)]^(1/e) with the Weibull exponent e = 1.5, which "
                "gives the tabulated 0.62, 0.53, 0.44, 0.33 and 0.21 for 95, 96, 97, 98 and 99 %.",
            ),
        ),
        related=("mechanical/M-3101", "mechanical/M-3106"),
        formula=_formula,
    )
)
