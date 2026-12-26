"""mechanical/J-3402 — span to depth limits and flange width of reinforced masonry (EN 1996-1-1)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EC_SCOPE, en1996, missing, scope_error

CALC_ID = "mechanical/J-3402"


_RATIOS = {  # Table 5.2
    "wall": {"simple": 35.0, "continuous": 45.0, "two_way": 45.0, "cantilever": 18.0},
    "beam": {"simple": 20.0, "continuous": 26.0, "cantilever": 7.0},
}


def _flange(v) -> float:
    if v["rib_width"] is None or v["flange_thickness"] is None or v["clear_height"] is None:
        raise missing(CALC_ID, "a flange needs more input.", "Give rib_width, flange_thickness and clear_height.")
    thickness, height = min(v["flange_thickness"], 0.5 * v["effective_depth"]), 1000.0 * v["clear_height"]
    both = v["flange"] == "t_shaped"
    width = min(v["rib_width"] + (12.0 if both else 6.0) * thickness, height / (3.0 if both else 6.0))
    if v["rib_spacing"] is not None:
        width = min(width, 1000.0 * v["rib_spacing"] / (1.0 if both else 2.0))
    return width


def _formula(v, ctx):
    depth, limit = v["effective_depth"], _RATIOS[v["member"]].get(v["support"])
    if limit is None:
        raise scope_error(CALC_ID, "a beam spans in one direction only.", "Choose another support.")
    if v["free_standing"] == "yes":
        if v["member"] == "beam":
            raise scope_error(CALC_ID, "only a wall can be free-standing.", "Set free_standing to no.")
        limit *= 1.3
    ratio = 1000.0 * v["span"] / depth
    out = {
        "ratio": ratio,
        "ratio_limit": limit,
        "largest_span": limit * depth / 1000.0,
        "least_depth": 1000.0 * v["span"] / limit,
    }
    use = [ratio / limit]
    if v["compressed_width"] is not None:
        width = v["compressed_width"]
        times, square = (25.0, 100.0) if v["support"] == "cantilever" else (60.0, 250.0)
        out["restraint_limit"] = min(times * width, square * width**2 / depth) / 1000.0
        if v["restraint_distance"] is not None:
            use.append(v["restraint_distance"] / out["restraint_limit"])
    elif v["restraint_distance"] is not None:
        raise missing(CALC_ID, "restraint_distance needs the width of the compressed face.", "Give compressed_width.")
    if v["flange"] is not None:
        out["flange_width"] = _flange(v)
    out["utilization"] = max(use)
    if out["utilization"] > 1.0 + 1e-9:
        ctx.warn("too_long", "A length is above its limit. Use a deeper member or closer supports.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Span to depth limits and flange width of reinforced masonry (EN 1996-1-1)",
        version="1.0.0",
        summary="Largest span of a reinforced masonry wall or beam for its depth, the largest distance of sideways supports of a beam, and the width of flange that acts with a rib.",
        keywords=(
            "reinforced masonry",
            "span to depth ratio",
            "lateral restraint",
            "effective flange width",
            "deflection",
            "配筋砌体",
            "跨高比",
            "侧向支承间距",
            "翼缘有效宽度",
            "挠度",
            "Eurocode 6",
            "EN 1996",
            "欧标砌体",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param("member", "wall: bends out of its plane. beam: a beam.", kind="choice", choices=("wall", "beam")),
            Param(
                "support",
                "simple, continuous, two_way: a wall that spans in two directions, or cantilever.",
                kind="choice",
                choices=("simple", "continuous", "two_way", "cantilever"),
            ),
            Param("span", "Effective span.", unit="m", symbol="l_ef", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "effective_depth",
                "Effective depth, or effective thickness of a wall.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "free_standing",
                "yes: a free-standing wall that is no part of a building, under wind, without a finish that could crack.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="part of a building",
            ),
            Param(
                "compressed_width",
                "Width of the compressed face of a beam midway between its sideways supports, or at the support of a cantilever.",
                unit="mm",
                symbol="b_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "restraint_distance",
                "Clear distance between sideways supports, or from the end of a cantilever to its support.",
                unit="m",
                symbol="l_r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flange",
                "t_shaped: flange on both sides of the rib. l_shaped: on one side.",
                kind="choice",
                choices=("t_shaped", "l_shaped"),
                required=False,
            ),
            Param(
                "rib_width",
                "Width of the rib or pocket, with a flange.",
                unit="mm",
                symbol="t_r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flange_thickness",
                "Thickness of the masonry of the flange.",
                unit="mm",
                symbol="t_f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "clear_height",
                "Clear height of the wall, with a flange.",
                unit="m",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rib_spacing",
                "Distance between ribs or other supports of the flange.",
                unit="m",
                symbol="l_r1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Largest ratio of a length to its limit. In order up to 1.", "1", "u"),
            Output("ratio", "Span over depth.", "1", "r"),
            Output("ratio_limit", "Largest span over depth.", "1", "r_max"),
            Output("largest_span", "Largest span for this depth.", "m", "l_max"),
            Output("least_depth", "Least depth for this span.", "mm", "d_min"),
            Output("restraint_limit", "Largest distance between sideways supports.", "m", "l_rmax"),
            Output("flange_width", "Width of the flange that counts.", "mm", "b_ef"),
        ),
        formulas=(
            "l_ef/d ≤ r_max",
            "l_r ≤ min(60·b_c, 250·b_c²/d)",
            "cantilever: l_r ≤ min(25·b_c, 100·b_c²/d)",
            "T: b_ef = min(t_r + 12·t_f, l_r1, h/3)",
            "L: b_ef = min(t_r + 6·t_f, l_r1/2, h/6)",
        ),
        assumptions=(
            "Within the limits the deflection and the cracks stay small enough without a calculation (7.3).",
            "The flange thickness counts up to half the effective depth.",
        ),
        limitations=(
            EC_SCOPE,
            "The flange must not be wider than the masonry that is there up to the next opening.",
            "The masonry between the ribs must span between them; check it as plain masonry.",
        ),
        sources=(
            en1996(
                "5.5.2.5, Table 5.2", "Limits of span to depth, and equations 5.13 to 5.16 for the sideways supports."
            ),
            en1996("6.6.3, Figure 6.6", "Effective width of flanges, equation 6.28."),
        ),
        related=(
            "mechanical/J-3401",
            "mechanical/J-3403",
            "mechanical/J-2411",
        ),
        formula=_formula,
    )
)
