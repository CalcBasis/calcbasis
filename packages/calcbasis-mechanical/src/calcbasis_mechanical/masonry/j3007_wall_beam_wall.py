"""mechanical/J-3007 — wall beam: shear of the wall and local pressure above the support (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import SCOPE, STRENGTH, gb50003, scope_error

CALC_ID = "mechanical/J-3007"


def _formula(v, ctx):
    span, thick, wall = v["span"], v["thickness"], min(v["wall_height"], v["span"])
    flange = v["flange_width"] / thick
    if flange < 1.0 - 1e-9:
        raise scope_error(CALC_ID, "the flange is narrower than the wall.", "Without a cross wall enter the thickness.")
    if v["storeys"] == "one":
        side = 1.0
    elif flange < 3.0 - 1e-9:
        side = 1.0
        ctx.warn(
            "small_flange", "Below three times the thickness the code gives no gain from the flange; none is used."
        )
    else:
        side = 1.3 + 0.05 * (min(flange, 7.0) - 3.0)
    cut = 1.0 if v["opening"] == "no" else 0.6 if v["storeys"] == "one" else 0.9
    share = 0.2 + (v["beam_depth"] + v["ring_beam"]) / 1000.0 / span
    resistance = side * cut * share * v["strength"] * thick * wall
    shear = v["top_shear"] if v["top_shear"] is not None else v["top_load"] * v["clear_span"] / 2.0
    local = 0.25 + 0.08 * flange
    bearing = local * v["strength"] * thick
    first, second = shear / resistance, v["top_load"] / bearing
    worst = first if flange >= 5.0 - 1e-9 else max(first, second)
    if worst > 1.0 + 1e-9:
        ctx.warn("overloaded", "The wall is overloaded: use stronger masonry, or concrete tie columns at the supports.")
    return {
        "utilization": worst,
        "shear": shear,
        "shear_resistance": resistance,
        "bearing_resistance": bearing,
        "shear_utilization": first,
        "bearing_utilization": second,
        "flange_factor": side,
        "opening_factor": cut,
        "bearing_factor": local,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Wall beam: shear of the wall and local pressure above the support (GB 50003)",
        version="1.0.0",
        summary="Shear resistance of the wall above a supporting beam, and the pressure in the masonry above the supports where the arch ends.",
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
            "wall shear",
            "local compression",
            "flange wall",
            "墙体受剪",
            "局部受压",
            "翼墙",
            "局压系数",
            "顶梁",
            "masonry",
            "GB 50003",
            "砌体结构",
        ),
        inputs=(
            Param(
                "top_load",
                "Design line load on the top of the wall beam (mechanical/J-3004).",
                unit="kN/m",
                symbol="Q_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "clear_span",
                "Clear span, to get the shear of a simple beam.",
                unit="m",
                symbol="l_n",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "top_shear",
                "Largest shear at the edge of a support from the load on the top, from an analysis of a continuous beam or frame. Omit it for a simple beam.",
                unit="kN",
                symbol="V_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "span",
                "Design span: for a masonry support the smaller of 1.1 times the clear span and the distance of the centres; for a frame the distance of the columns.",
                unit="m",
                symbol="l_0",
                hard_min=0.0,
                hard_min_exclusive=True,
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
            Param("thickness", "Thickness of the wall.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "ring_beam",
                "Depth of the concrete ring beam at the top of the wall. 0: none.",
                unit="mm",
                symbol="h_t",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "flange_width",
                "Width of the cross wall at the support that counts as a flange: at most 3.5 times the wall thickness and a sixth of the span to each side.",
                unit="mm",
                symbol="b_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "storeys",
                "one: wall beam of one storey. several: more storeys on the beam.",
                kind="choice",
                choices=("one", "several"),
            ),
            Param(
                "opening",
                "yes: the span has a door or window in the storey above the beam.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="solid wall",
            ),
            STRENGTH,
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("shear", "Shear in the wall.", "kN", "V"),
            Output("shear_resistance", "Shear that the wall carries.", "kN", "V_R"),
            Output("bearing_resistance", "Line load that the masonry above the support carries.", "kN/m", "Q_R"),
            Output("shear_utilization", "Shear over its resistance.", "1", "u_V"),
            Output("bearing_utilization", "Line load over its resistance.", "1", "u_Q"),
            Output("flange_factor", "Factor for the flange.", "1", "ξ_1"),
            Output("opening_factor", "Factor for the opening.", "1", "ξ_2"),
            Output("bearing_factor", "Factor for the local pressure.", "1", "ξ"),
        ),
        formulas=(
            "V_2 ≤ V_R = ξ_1·ξ_2·(0.2 + h_b/l_0 + h_t/l_0)·f·h·h_w",
            "ξ_1 = 1 for one storey; else 1.3 for b_f/h = 3 to 1.5 for b_f/h ≥ 7",
            "ξ_2 = 1; with an opening 0.9 for several storeys, 0.6 for one",
            "Q_2 ≤ Q_R = ξ·f·h, ξ = 0.25 + 0.08·b_f/h",
            "simple beam: V_2 = Q_2·l_n/2",
        ),
        assumptions=(
            "The brickwork is GB 50003 masonry of solid, perforated or concrete bricks or of blocks, at least M10, with units of at least MU10.",
            "Wall and beam work together as an arch with a tie: the wall is not cut below its ring beam later.",
            "From b_f/h = 5 the code asks for no check of the local pressure; the utilization then takes the shear alone.",
        ),
        limitations=(
            SCOPE,
            "Neither check is needed where concrete tie columns of at least 240 by 240 mm run from top to bottom through the wall at the supports, nor for a wall beam that carries only its own wall.",
            "A wall beam with floors needs a cross wall of at least three times the wall thickness at its supports, or tie columns.",
        ),
        sources=(
            gb50003(
                "7.3.3, 7.3.5, 7.3.9, 7.3.10, 7.3.12", "Equations 7.3.9, 7.3.10-1 and 7.3.10-2 with their factors."
            ),
        ),
        related=(
            "mechanical/J-1001",
            "mechanical/J-3004",
            "mechanical/J-3005",
            "mechanical/J-3006",
        ),
        formula=_formula,
    )
)
