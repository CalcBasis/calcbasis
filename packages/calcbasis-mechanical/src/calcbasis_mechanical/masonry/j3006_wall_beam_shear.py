"""mechanical/J-3006 — wall beam: shear force in the supporting beam (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import OWN_LOAD, SCOPE, SELF_BEARING, TOP_LOAD, gb50003, missing

CALC_ID = "mechanical/J-3006"


def _shear(v, shear, load):
    if v[shear] is not None:
        return v[shear]
    if v[load] is None or v["clear_span"] is None:
        raise missing(CALC_ID, f"{shear} is missing.", f"Give {shear}, or {load} and clear_span for a simple beam.")
    return v[load] * v["clear_span"] / 2.0


def _formula(v, ctx):
    opening = v["opening"] == "yes"
    if v["self_bearing"] == "yes":
        part = 0.5 if opening else 0.45
    else:
        part = (0.7 if v["support"] == "middle" else 0.6) + (0.1 if opening else 0.0)
    own, top = _shear(v, "own_shear", "own_load"), _shear(v, "top_shear", "top_load")
    return {"shear": own + part * top, "shear_factor": part, "own_part": own, "top_part": top}


register(
    Calculation(
        id=CALC_ID,
        name="Wall beam: shear force in the supporting beam (GB 50003)",
        version="1.0.0",
        summary="Design shear force at the edge of a support of the beam below a wall, with the composite action of the wall.",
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
            "shear force",
            "shear coefficient",
            "托梁剪力",
            "斜截面受剪",
            "剪力系数",
            "masonry",
            "GB 50003",
            "砌体结构",
        ),
        inputs=(
            SELF_BEARING,
            Param(
                "support",
                "edge: support at the end of the beam. middle: support between two spans.",
                kind="choice",
                choices=("edge", "middle"),
                required=False,
                default="edge",
                default_reason="beam with one span",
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
            OWN_LOAD,
            TOP_LOAD,
            Param(
                "clear_span",
                "Clear span of a simple beam, to get the shear from the line loads.",
                unit="m",
                symbol="l_n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "own_shear",
                "Shear at the edge of the support from the loads on the beam itself, from an analysis. Omit it for a simple beam with own_load.",
                unit="kN",
                symbol="V_1",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "top_shear",
                "The same from the load on the top of the wall beam.",
                unit="kN",
                symbol="V_2",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("shear", "Design shear force of the beam.", "kN", "V_b"),
            Output("shear_factor", "Part of the shear from the top that stays in the beam.", "1", "β_v"),
            Output("own_part", "Shear from the loads on the beam itself.", "kN", "V_1b"),
            Output("top_part", "Full shear from the load on the top.", "kN", "V_2b"),
        ),
        formulas=(
            "V_b = V_1 + β_v·V_2",
            "β_v = 0.6 at an edge support, 0.7 at a middle support; with an opening 0.7 and 0.8",
            "own wall only: β_v = 0.45, with an opening 0.5",
            "simple beam: V_1 = Q_1·l_n/2, V_2 = Q_2·l_n/2",
        ),
        assumptions=(
            "The brickwork is GB 50003 masonry of solid, perforated or concrete bricks or of blocks, at least M10, with units of at least MU10.",
            "Wall and beam work together as an arch with a tie: the wall is not cut below its ring beam later.",
        ),
        limitations=(
            SCOPE,
            "The shear strength of the beam follows from GB/T 50010 as for any beam in bending (mechanical/R-2102).",
            "Beside an opening the close stirrups go on for at least the depth of the beam past the edge of the opening.",
        ),
        sources=(gb50003("7.3.8, 7.3.12", "Equation 7.3.8 with its factors, and the stirrups beside openings."),),
        related=(
            "mechanical/J-3004",
            "mechanical/J-3005",
            "mechanical/J-3007",
            "mechanical/R-2102",
        ),
        formula=_formula,
    )
)
