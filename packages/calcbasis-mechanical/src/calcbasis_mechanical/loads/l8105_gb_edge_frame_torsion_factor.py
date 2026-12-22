"""mechanical/L-8105 — edge-frame amplification for torsion without coupled analysis, GB/T 50011 5.2.3 item 1."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb_seismic_sources import gb50011

CALC_ID = "mechanical/L-8105"

FACTOR = {"short_side": 1.15, "long_side": 1.05, "low_torsional_stiffness": 1.3}

SOURCE = gb50011(
    "5.2.3 item 1",
    "Regular structures analysed without torsional coupling: the effects of the members of the two edge frames "
    "parallel to the seismic action are multiplied by 1.15 on the short sides and 1.05 on the long sides, by not "
    "less than 1.3 on the perimeter when the torsional stiffness is small; corner members take the factors of "
    "both directions.",
)


def _formula(v, ctx):
    factor = FACTOR[v["edge"]]
    corner = v["corner_member"] == "yes"
    if corner:
        other = FACTOR[v["other_edge"]] if v["other_edge"] else factor
        out = {"amplification_factor": factor, "corner_factor_other_direction": other}
        ctx.warn("corner_member", "A corner member takes the factor of each direction for the effects of that "
                 "direction's seismic action.")  # fmt: skip
    else:
        out = {"amplification_factor": factor}
    if v["seismic_effect"] is not None:
        out["amplified_effect"] = factor * v["seismic_effect"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Edge-frame torsion amplification factor (GB 50011)",
        version="1.0.0",
        summary=(
            "Factor on the seismic effects of the edge frames of a regular structure analysed without "
            "torsional coupling, by GB/T 50011-2010 (2024 edition) 5.2.3 item 1: 1.15 for the short sides, 1.05 "
            "for the long sides, at least 1.3 on the perimeter when the torsional stiffness is small."
        ),
        keywords=(
            "GB 50011",
            "torsion amplification",
            "edge frame factor",
            "accidental torsion",
            "扭转效应增大系数",
            "边榀构件",
            "扭转耦联",
            "地震作用效应增大",
            "抗震",
        ),
        inputs=(
            Param(
                "edge",
                "Edge of the plan the frame lies on: short_side, long_side, or low_torsional_stiffness (all "
                "perimeter members of a structure with small torsional stiffness).",
                kind="choice",
                choices=tuple(FACTOR),
            ),
            Param(
                "corner_member",
                "Whether the member is at a corner (factors of both directions).",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="an ordinary edge member",
            ),  # fmt: skip
            Param(
                "other_edge",
                "For a corner member, the edge in the other direction.",
                kind="choice",
                choices=tuple(FACTOR),
                required=False,
            ),  # fmt: skip
            Param(
                "seismic_effect",
                "Seismic effect of the member from the planar analysis (force or moment, any "
                "unit; returned in the same unit).",
                symbol="S_E",
                required=False,
            ),  # fmt: skip
        ),
        outputs=(
            Output("amplification_factor", "Factor on the edge-frame seismic effects.", "1", "η_t"),
            Output("amplified_effect", "Seismic effect times the factor.", "1", "η_t S_E"),
            Output(
                "corner_factor_other_direction", "Factor for the other direction of a corner member.", "1", "η_t,2"
            ),  # fmt: skip
        ),
        formulas=(
            "η_t = 1.15 (short side), 1.05 (long side)",
            "η_t ≥ 1.3 (perimeter, small torsional stiffness)",
        ),
        assumptions=("A regular structure whose seismic effects come from an analysis without torsional coupling.",),
        limitations=(
            "Irregular structures need the coupled modal analysis of 5.2.3 item 2.",
            "The 1.3 is a minimum; a larger value may be needed for very flexible plans.",
        ),
        sources=(SOURCE,),
        related=("mechanical/L-8101",),
        formula=_formula,
    )
)
