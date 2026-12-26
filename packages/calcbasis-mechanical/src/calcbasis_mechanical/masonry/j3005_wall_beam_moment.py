"""mechanical/J-3005 — wall beam: moment and tension in the supporting beam (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import OWN_LOAD, SCOPE, SELF_BEARING, TOP_LOAD, WALL_BEAM, gb50003, missing, wrong

CALC_ID = "mechanical/J-3005"


def _moment(v, moment, load):
    if v[moment] is not None:
        return v[moment]
    if v["beam_type"] == "continuous":
        raise missing(CALC_ID, f"a continuous wall beam needs {moment}.", "Take it from an analysis of the beam.")
    if v[load] is None:
        raise missing(CALC_ID, f"{load} or {moment} is missing.", "Give one of the two.")
    return v[load] * v["span"] ** 2 / 8.0


def _formula(v, ctx):
    span, simple = v["span"], v["beam_type"] == "simple"
    own, top = _moment(v, "own_moment", "own_load"), _moment(v, "top_moment", "top_load")
    height = min(v["wall_height"], span)
    depth = height + v["beam_depth"] / 2000.0
    ratio, edge = v["beam_depth"] / 1000.0 / span, v["opening_distance"]
    place = None if edge is None else min(edge / span, 0.35)
    if simple:
        opening = 1.0 if place is None else 4.5 - 10.0 * place
        part, pull = opening * (1.7 * min(ratio, 1.0 / 6.0) - 0.03), 0.44 + 2.1 * height / span
    else:
        opening = 1.0 if place is None else 3.8 - 8.0 * place
        part, pull = opening * (2.7 * min(ratio, 1.0 / 7.0) - 0.08), 0.8 + 2.6 * height / span
    alone = v["self_bearing"] == "yes"
    if alone and simple:
        part, pull = 0.8 * part, 0.8 * pull
    if ratio < (1.0 / 15.0 if alone else 0.1) - 1e-9 or height / span < (1.0 / 3.0 if alone else 0.4) - 1e-9:
        raise wrong(CALC_ID, "the beam or the wall is too low for composite action.", "See mechanical/J-3004.")
    if place is not None and place < 0.07 - 1e-9:
        raise wrong(CALC_ID, "the opening is too close to the support.", "It must be at least 0.07·l_0 away.")
    part = min(part, 1.0)
    moment, tension = own + part * top, pull * top / depth
    out = {
        "moment": moment,
        "tension": tension,
        "moment_factor": part,
        "tension_factor": pull,
        "opening_factor": opening,
        "section_depth": depth,
    }
    if tension > 0.0:
        out["eccentricity"] = 1000.0 * moment / tension
    ends = v["own_support_moment"], v["top_support_moment"]
    if None not in ends:
        out["support_factor"] = 0.4 if place is None else 0.75 - place
        out["support_moment"] = ends[0] + out["support_factor"] * ends[1]
    elif ends != (None, None):
        raise missing(CALC_ID, "the support needs both moments.", "Give own_support_moment and top_support_moment.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wall beam: moment and tension in the supporting beam (GB 50003)",
        version="1.0.0",
        summary="Moment and axial tension at midspan and moment at the support of the beam below a wall, with the composite action of the wall.",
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
            "moment coefficient",
            "axial tension",
            "托梁弯矩",
            "轴心拉力",
            "偏心受拉",
            "弯矩系数",
            "masonry",
            "GB 50003",
            "砌体结构",
        ),
        inputs=(
            WALL_BEAM,
            SELF_BEARING,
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
            Param(
                "opening_distance",
                "Distance from the edge of the opening to the centre of the nearest support. Omit it for a wall without an opening.",
                unit="m",
                symbol="a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            OWN_LOAD,
            TOP_LOAD,
            Param(
                "own_moment",
                "Largest midspan moment from the loads on the beam itself, from an analysis of the beam or frame. Omit it for a simple beam with own_load.",
                unit="kN*m",
                symbol="M_1",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "top_moment",
                "The same from the load on the top of the wall beam. Omit it for a simple beam with top_load.",
                unit="kN*m",
                symbol="M_2",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "own_support_moment",
                "Moment at the support from the loads on the beam itself, as a positive number.",
                unit="kN*m",
                symbol="M_1j",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "top_support_moment",
                "The same from the load on the top of the wall beam.",
                unit="kN*m",
                symbol="M_2j",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("moment", "Design moment at midspan.", "kN*m", "M_b"),
            Output("tension", "Design tension that acts with it.", "kN", "N_bt"),
            Output("support_moment", "Design moment at the support.", "kN*m", "M_bj"),
            Output("eccentricity", "Moment over tension at midspan.", "mm", "e_0"),
            Output("moment_factor", "Part of the moment from the top that stays in the beam.", "1", "α_M"),
            Output("tension_factor", "Factor for the tension.", "1", "η_N"),
            Output("opening_factor", "Factor for the opening.", "1", "ψ_M"),
            Output("support_factor", "Part of the support moment from the top that stays in the beam.", "1", "α_Mj"),
            Output("section_depth", "Depth between the pair of forces.", "m", "H_0"),
        ),
        formulas=(
            "M_b = M_1 + α_M·M_2, N_bt = η_N·M_2/H_0",
            "simple: α_M = ψ_M·(1.7·h_b/l_0 - 0.03), h_b/l_0 ≤ 1/6",
            "simple: ψ_M = 4.5 - 10·a/l_0, η_N = 0.44 + 2.1·h_w/l_0",
            "continuous: α_M = ψ_M·(2.7·h_b/l_0 - 0.08), h_b/l_0 ≤ 1/7",
            "continuous: ψ_M = 3.8 - 8·a/l_0, η_N = 0.8 + 2.6·h_w/l_0",
            "no opening: ψ_M = 1; a ≤ 0.35·l_0, h_w ≤ l_0, α_M ≤ 1",
            "simple beam with its own wall only: α_M and η_N times 0.8",
            "M_bj = M_1j + α_Mj·M_2j, α_Mj = 0.4, with an opening 0.75 - a/l_0",
            "H_0 = h_w + 0.5·h_b",
        ),
        assumptions=(
            "The brickwork is GB 50003 masonry of solid, perforated or concrete bricks or of blocks, at least M10, with units of at least MU10.",
            "Wall and beam work together as an arch with a tie: the wall is not cut below its ring beam later.",
            "Moments of a continuous beam or frame come from an ordinary elastic analysis with the full loads.",
        ),
        limitations=(
            SCOPE,
            "The bars at midspan follow from moment and tension together (mechanical/R-4112), those at the support from the moment alone (mechanical/R-2002).",
            "At least 0.6 % of bars at midspan; bars at the top along the whole beam of at least 0.4 times those at the bottom.",
            "The beam alone must also carry the loads during construction.",
        ),
        sources=(gb50003("7.3.3, 7.3.6, 7.3.12", "Equations 7.3.6-1 to 7.3.6-10 and the rules for the bars."),),
        related=(
            "mechanical/J-3004",
            "mechanical/J-3006",
            "mechanical/J-3007",
            "mechanical/R-4112",
            "mechanical/R-2002",
        ),
        formula=_formula,
    )
)
