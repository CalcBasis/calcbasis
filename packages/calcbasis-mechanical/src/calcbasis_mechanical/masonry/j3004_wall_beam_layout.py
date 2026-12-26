"""mechanical/J-3004 — wall beam: design span, loads and limits of its shape (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import SCOPE, SELF_BEARING, gb50003, gb55007, missing, wrong

CALC_ID = "mechanical/J-3004"


def _formula(v, ctx):
    alone, close = v["self_bearing"] == "yes", 1e-9
    if alone and v["floor_load"] + v["upper_load"] + v["point_loads"] > 0.0:
        raise wrong(CALC_ID, "a self-bearing wall beam has no floors on it.", "Set self_bearing to no.")
    centres = v["support_distance"]
    if centres < v["clear_span"]:
        raise wrong(CALC_ID, "the centres of the supports are closer than the clear span.", "Check the two lengths.")
    span = centres if v["support"] == "frame" else min(1.1 * v["clear_span"], centres)
    height, total = v["wall_height"], v["total_height"]
    if total < height:
        raise wrong(CALC_ID, "the whole wall is lower than its first storey.", "Check total_height and wall_height.")
    beam = v["beam_depth"] / 1000.0
    counted, wall = min(height, span), v["wall_weight"] * total
    failed = []

    def limit(met, code, text):
        if not met:
            failed.append(code)
            ctx.warn(code, text)

    limit(total <= 18.0 + close, "tall_wall", "The wall is higher than 18 m.")
    limit(span <= (12.0 if alone else 9.0) + close, "long_span", "The span is longer than the code allows.")
    limit(height / span >= (1.0 / 3.0 if alone else 0.4) - close, "low_wall", "The wall is too low for the span.")
    limit(beam / span >= (1.0 / 15.0 if alone else 0.1) - close, "shallow_beam", "The beam is too shallow.")
    out = {}
    wide, high, edge = v["opening_width"], v["opening_height"], v["opening_distance"]
    if any(x is not None for x in (wide, high, edge)):
        if None in (wide, high, edge):
            raise missing(
                CALC_ID, "an opening needs three sizes.", "Give opening_width, opening_height and opening_distance."
            )
        out["opening_ratio"] = wide / span
        limit(wide / span <= (0.8 if alone else 0.3) + close, "wide_opening", "The opening is too wide.")
        if alone:
            low_enough = height - high >= 0.5 - close
        else:
            low_enough = high <= 5.0 * height / 6.0 + close and height - high >= 0.4 - close
        limit(low_enough, "tall_opening", "The opening comes too close to the top of the wall.")
        share = 0.07 if v["nearest_support"] == "middle" else 0.1 if alone else 0.15
        limit(edge >= share * span - close, "opening_at_support", "The opening is too close to the support.")
    deepest = 1.0 / 6.0 if edge is not None and edge < span / 3.0 else 1.0 / 7.0
    if beam / span > deepest + close:
        ctx.warn("deep_beam", "A beam this deep draws the load to midspan; 1/7 of the span, or 1/6, is enough.")
    return out | {
        "span": span,
        "own_load": 0.0 if alone else v["beam_weight"] + v["floor_load"],
        "top_load": wall + (v["beam_weight"] if alone else v["upper_load"] + v["point_loads"] / span),
        "construction_load": v["beam_weight"] + v["site_load"] + v["wall_weight"] * min(total, span / 3.0),
        "counted_height": counted,
        "section_depth": counted + 0.5 * beam,
        "wall_ratio": height / span,
        "beam_ratio": beam / span,
        "failed_limits": float(len(failed)),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Wall beam: design span, loads and limits of its shape (GB 50003)",
        version="1.0.0",
        summary="Design span and depth of a wall that works together with the beam below it, the loads for use and construction, and a check of the shape that the code asks for.",
        keywords=(
            "wall beam",
            "concrete beam below a brick wall",
            "beam that carries a wall and floors",
            "arching",
            "supporting beam",
            "transfer beam",
            "composite action",
            "墙梁",
            "托梁",
            "墙梁组合作用",
            "简支墙梁",
            "连续墙梁",
            "框支墙梁",
            "design loads",
            "construction load",
            "opening limits",
            "计算荷载",
            "计算跨度",
            "适用条件",
            "施工阶段荷载",
            "masonry",
            "GB 50003",
            "砌体结构",
        ),
        inputs=(
            SELF_BEARING,
            Param(
                "clear_span", "Clear span of the beam.", unit="m", symbol="l_n", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "support_distance",
                "Distance between the centres of the supports.",
                unit="m",
                symbol="l_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "support",
                "masonry, or frame: the beam is part of a concrete frame.",
                kind="choice",
                choices=("masonry", "frame"),
                required=False,
                default="masonry",
                default_reason="beam on walls or piers",
            ),
            Param(
                "beam_depth",
                "Depth of the supporting beam.",
                unit="mm",
                symbol="h_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_height",
                "Height of the wall in the storey above the beam, with its ring beam. More than the span counts as the span.",
                unit="m",
                symbol="h_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "total_height",
                "Height of the whole wall from the top of the beam to the eaves.",
                unit="m",
                symbol="H_t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "opening_width",
                "Width of the opening in this span.",
                unit="m",
                symbol="b_h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "opening_height",
                "Height of the top of the opening above the beam.",
                unit="m",
                symbol="h_h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "opening_distance",
                "Distance from the edge of the opening to the centre of the nearest support.",
                unit="m",
                symbol="a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "nearest_support",
                "Support nearest to the opening.",
                kind="choice",
                choices=("edge", "middle"),
                required=False,
                default="edge",
                default_reason="support at the end of the beam",
            ),
            Param("beam_weight", "Design weight of the beam.", unit="kN/m", symbol="g_b", hard_min=0.0),
            Param(
                "wall_weight",
                "Design weight of one square metre of the wall face, with plaster.",
                unit="kN/m**2",
                symbol="g_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "floor_load",
                "Design load from the floor that rests on the beam, dead and live.",
                unit="kN/m",
                symbol="q_f",
                required=False,
                default=0.0,
                default_reason="no floor at the beam",
                hard_min=0.0,
            ),
            Param(
                "upper_load",
                "Design load from all floors and the roof above, dead and live, without the wall.",
                unit="kN/m",
                symbol="q_u",
                required=False,
                default=0.0,
                default_reason="no floor on the wall",
                hard_min=0.0,
            ),
            Param(
                "point_loads",
                "Sum of the design point loads on the wall beam; they are spread over the span.",
                unit="kN",
                symbol="F_u",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "site_load",
                "Design load from the floor at the beam during construction, dead and live.",
                unit="kN/m",
                symbol="q_s",
                required=False,
                default=0.0,
                default_reason="no floor at the beam",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("span", "Design span.", "m", "l_0"),
            Output("own_load", "Design load on the top of the beam.", "kN/m", "Q_1"),
            Output("top_load", "Design load on the top of the wall beam.", "kN/m", "Q_2"),
            Output("construction_load", "Design load on the beam alone during construction.", "kN/m", "q_c"),
            Output("counted_height", "Height of the wall that counts.", "m", "h_w0"),
            Output(
                "section_depth", "Depth between the beam and the top of the wall for the pair of forces.", "m", "H_0"
            ),
            Output("wall_ratio", "Height of the wall over the span.", "1", "r_w"),
            Output("beam_ratio", "Depth of the beam over the span.", "1", "r_b"),
            Output("opening_ratio", "Width of the opening over the span.", "1", "r_h"),
            Output("failed_limits", "Number of limits on the shape that are not met; 0: all are met.", "1", "n_f"),
        ),
        formulas=(
            "l_0 = min(1.1·l_n, l_c), on a frame l_c",
            "h_w0 = min(h_w, l_0), H_0 = h_w0 + 0.5·h_b",
            "floors on the wall: Q_1 = g_b + q_f, Q_2 = g_w·H_t + q_u + F_u/l_0",
            "own wall only: Q_1 = 0, Q_2 = g_b + g_w·H_t",
            "q_c = g_b + q_s + g_w·min(H_t, l_0/3)",
            "H_t ≤ 18 m; l_0 ≤ 9 m, own wall only 12 m",
            "h_w/l_0 ≥ 0.4, own wall only 1/3; h_b/l_0 ≥ 1/10, own wall only 1/15",
            "b_h/l_0 ≤ 0.3, own wall only 0.8",
            "h_h ≤ 5·h_w/6 and h_w - h_h ≥ 0.4 m, own wall only h_w - h_h ≥ 0.5 m",
            "a ≥ 0.15·l_0 at an edge support (own wall only 0.1·l_0), 0.07·l_0 at a middle one",
        ),
        assumptions=(
            "The weight of the wall is taken without deducting openings, which is on the safe side.",
            "For several unequal spans the code takes the mean span as the limit of the height that counts, and the longest span for the wall weight during construction. Enter those spans apart where they matter.",
        ),
        limitations=(
            SCOPE,
            "Only one opening per span, in the same place in every storey if possible.",
            "An opening beside a concrete tie column of the wall, with at least 240 mm between them, may stand closer to the support.",
            "With an opening the construction load must also be checked with the real weight of the wall below its top.",
            "Walls of reinforced blockwork have wider limits.",
        ),
        sources=(
            gb50003("7.3.2 to 7.3.4", "Table 7.3.2, the lengths of Figure 7.3.3 and the loads."),
            gb55007(
                "4.2.3",
                "Asks for these limits on the shape, and forbids plain masonry supports below wall beams that carry floors.",
            ),
        ),
        related=(
            "mechanical/J-3001",
            "mechanical/J-3005",
            "mechanical/J-3006",
            "mechanical/J-3007",
        ),
        formula=_formula,
    )
)
