"""mechanical/J-1304 — moment that a floor beam brings into a masonry wall (GB 50003)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SCOPE, gb50003, missing, wrong

CALC_ID = "mechanical/J-1304"


def _formula(v, ctx):
    reaction, above, h = v["beam_reaction"], v["load_above"], v["wall_thickness"]
    inner = v["inner_distance"] if v["inner_distance"] is not None else 0.5 * h
    if 0.4 * v["effective_bearing"] > 2.0 * inner:
        raise wrong(CALC_ID, "the reaction would act outside the wall.", "Check effective_bearing and wall_thickness.")
    total = reaction + above
    moment = (reaction * (inner - 0.4 * v["effective_bearing"]) - above * v["offset_above"]) / 1000.0
    out = {"moment": moment, "total_load": total, "eccentricity": 1000.0 * moment / total}
    names = ("bearing_length", "beam_span", "beam_load", "wall_height")
    given = [n for n in names if v[n] is not None]
    if (v["upper_thickness"] is None) != (v["upper_height"] is None):
        raise missing(CALC_ID, "the wall above needs its thickness and its height.", "Give both or none.")
    if not given:
        return out
    if len(given) < len(names):
        lacking = ", ".join(n for n in names if v[n] is None)
        raise missing(CALC_ID, f"the end restraint also needs {lacking}.", "Give all of them or none.")
    if v["bearing_length"] > 2.0 * inner:
        raise wrong(CALC_ID, "the beam bears on more than the thickness of the wall.", "Check bearing_length.")
    fixed = v["beam_load"] * v["beam_span"] ** 2 / 12.0
    factor = 0.2 * math.sqrt(v["bearing_length"] / h)
    lower = h**3 / v["wall_height"]
    upper = v["upper_thickness"] ** 3 / v["upper_height"] if v["upper_height"] is not None else 0.0
    share = lower / (lower + upper)
    held = factor * fixed
    out.update(
        {
            "fixed_end_moment": fixed,
            "restraint_factor": factor,
            "restraint_moment": held,
            "lower_moment": held * share,
            "upper_moment": held * (1.0 - share),
            "restraint_eccentricity": 1000.0 * held * share / total,
        }
    )
    if v["beam_span"] <= 9.0:
        ctx.warn("short_beam", "The code asks for the end restraint only for beams of more than 9 m.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Moment that a floor beam brings into a masonry wall (GB 50003)",
        version="1.0.0",
        summary="Eccentric moment at the top of a masonry wall from the reaction of a floor beam and the load from above, and for long beams the end restraint moment that is shared between the wall above and the wall below.",
        keywords=(
            "beam reaction",
            "eccentricity",
            "masonry wall",
            "end restraint",
            "floor beam",
            "bearing wall",
            "偏心弯矩",
            "梁端支承压力",
            "梁端约束弯矩",
            "0.4a0",
            "跨度大于9m",
            "墙体线刚度",
            "砌体结构",
            "GB 50003",
        ),
        inputs=(
            Param(
                "beam_reaction",
                "Design reaction of the beam.",
                unit="kN",
                symbol="N_l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "load_above",
                "Design load from the storeys above.",
                unit="kN",
                symbol="N_u",
                required=False,
                default=0.0,
                default_reason="top storey",
                hard_min=0.0,
            ),
            Param(
                "offset_above",
                "Distance of the load from above from the axis of this wall, positive towards the outer face.",
                unit="mm",
                symbol="e_u",
                default=0.0,
                default_reason="walls of equal thickness in one line",
            ),
            Param(
                "wall_thickness",
                "Thickness of the wall below the beam, or 3.5·i of a wall with pilasters.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inner_distance",
                "Distance from the axis of the wall to its inner face. Give it for a wall with pilasters.",
                unit="mm",
                symbol="y",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "effective_bearing",
                "Effective bearing length of the beam, from mechanical/J-2102 or J-2103.",
                unit="mm",
                symbol="a_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bearing_length",
                "Real bearing length of the beam. Needed for the end restraint.",
                unit="mm",
                symbol="a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "beam_span",
                "Span of the beam. Needed for the end restraint.",
                unit="m",
                symbol="l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "beam_load",
                "Design load along the beam. Needed for the end restraint.",
                unit="kN/m",
                symbol="q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_height",
                "Height of the wall below. Needed for the end restraint.",
                unit="m",
                symbol="H_l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "upper_thickness",
                "Thickness of the wall above. Leave it out in the top storey.",
                unit="mm",
                symbol="h_u",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "upper_height",
                "Height of the wall above.",
                unit="m",
                symbol="H_u",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output(
                "moment",
                "Moment at the top of the wall from the offset loads, positive if it bends the wall inwards at the beam.",
                "kN*m",
                "M",
            ),
            Output("eccentricity", "Distance of the total load from the axis of the wall.", "mm", "e"),
            Output("total_load", "Load at the top of the wall.", "kN", "N"),
            Output("fixed_end_moment", "End moment of the beam if both ends were fixed.", "kN*m", "M_F"),
            Output("restraint_factor", "Share of it that the walls really hold.", "1", "γ"),
            Output("restraint_moment", "End restraint moment.", "kN*m", "M_c"),
            Output("lower_moment", "Part of it at the top of the wall below.", "kN*m", "M_cl"),
            Output("upper_moment", "Part of it at the foot of the wall above.", "kN*m", "M_cu"),
            Output("restraint_eccentricity", "Eccentricity in the wall below from the end restraint.", "mm", "e_c"),
        ),
        formulas=(
            "M = N_l·(y − 0.4·a_0) − N_u·e_u, y = h/2 for a plain wall",
            "e = M/N, N = N_l + N_u",
            "M_c = γ·M_F, γ = 0.2·√(a/h), M_F = q·l²/12",
            "M_cl = M_c·i_l/(i_l + i_u), i_l = h³/H_l, i_u = h_u³/H_u",
        ),
        assumptions=(
            "The load from above acts in the axis of the wall above.",
            "The beam carries an even load, and its two ends are held alike.",
            "Thickness 3.5·i stands for the stiffness of a wall with pilasters.",
        ),
        limitations=(
            SCOPE,
            "Holds for the rigid scheme (mechanical/J-1301). The moment falls in a straight line to zero at the foot of the storey.",
            "The moment of the end restraint is checked on its own, not added to the other one.",
            "For slabs the reaction acts at 0.4 times the real bearing length from the inner face.",
        ),
        sources=(
            gb50003(
                "4.2.5",
                "Place of the beam reaction, load from above, and Eq. 4.2.5 for the end restraint of beams of more than 9 m.",
            ),
        ),
        related=(
            "mechanical/J-1301",
            "mechanical/J-1303",
            "mechanical/J-2001",
            "mechanical/J-2003",
            "mechanical/J-2102",
        ),
        formula=_formula,
    )
)
