"""mechanical/R-3303 — Punching of a slab with a moment at the column (GB/T 50010)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import positive, punching_depth_factor
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    gb50010,
)
from ._slab import (
    COLUMN,
    PLACE,
    check_place,
    perimeter,
    punching_factors,
    section_moment,
)

CALC_ID = "mechanical/R-3303"


def _formula(v, ctx):
    b, h, _ = check_place(v, CALC_ID)
    h0, place, force = v["effective_depth"], v["place"], v["force"] * 1000.0
    around = perimeter(place, b, h, h0 / 2.0)
    deep = section_moment(h, b, h0, place != "inner", place == "corner")
    wide = section_moment(b, h, h0, place == "corner", place != "inner")

    def stress(part, moment):
        near = part["share"] * (moment - force * part["offset"]) * part["near"] / part["inertia"]
        far = part["share"] * (force * part["offset"] - moment) * part["far"] / part["inertia"]
        return near, far

    sides = (stress(deep, v["moment"] * 1e6), stress(wide, v["cross_moment"] * 1e6))
    extra = sum(max(pair) for pair in sides)
    total = force + extra * around * h0
    one, two = punching_factors(place, b, h, False, h0, around)
    depth, ft = punching_depth_factor(v["thickness"]), CONCRETE[v["concrete"]][1]
    capacity = 0.7 * depth * ft * min(one, two) * around * h0
    if total > capacity * (1.0 + 1e-9):
        ctx.warn(
            "punching_exceeded",
            "The column punches through. Make the slab thicker, add a column head, or add shear steel (R-3302).",
        )
    result = {
        "equivalent_force": total / 1000.0,
        "utilization": 100.0 * total / capacity,
        "capacity": capacity / 1000.0,
        "raise_factor": total / force,
        "moment_stress": extra,
        "perimeter": around,
        "share": deep["share"],
        "inertia": deep["inertia"],
        "near_distance": deep["near"],
        "far_distance": deep["far"],
        "offset": deep["offset"],
        "side": 1.0 if sides[0][0] >= sides[0][1] else 2.0,
    }
    if v["cross_moment"] != 0.0 or place == "corner":
        result.update({"cross_share": wide["share"], "cross_inertia": wide["inertia"], "cross_offset": wide["offset"]})
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Punching of a slab with a moment at the column (GB/T 50010)",
        version="1.0.0",
        summary="Punching force that stands for the axial force and the moment between a concrete slab and its column, for a column inside the slab, at an edge or at a corner, with the punching check, to GB/T 50010, 6.5.6 and Appendix F.",
        keywords=(
            "unbalanced moment",
            "punching with moment",
            "equivalent punching force",
            "slab column joint",
            "eccentric punching",
            "edge column",
            "不平衡弯矩",
            "等效集中反力",
            "板柱节点",
            "临界截面",
            "偏心冲切",
            "类似极惯性矩",
            "GB 50010",
        ),
        inputs=(
            positive(
                "force",
                "Punching force: change of the axial force in the column over the floor, less the load on the slab inside the cone.",
                "kN",
                "F_l",
            ),
            Param(
                "moment",
                "Moment between slab and column along column_depth, about the axis of the column. Positive if it presses on the side inside the slab.",
                unit="kN*m",
                symbol="M",
                default=0.0,
                default_reason="no moment in this direction",
            ),
            Param(
                "cross_moment",
                "The same along column_width.",
                unit="kN*m",
                symbol="M_c",
                default=0.0,
                default_reason="no moment in this direction",
            ),
            *COLUMN,
            PLACE,
            positive("thickness", "Thickness of the slab.", "mm", "h"),
            positive("effective_depth", "Mean effective depth of the two layers of bars.", "mm", "h_0"),
            CONCRETE_GRADE,
        ),
        outputs=(
            Output(
                "equivalent_force",
                "Punching force that stands for force and moment. Use it in R-3301 or R-3302.",
                "kN",
                "F_eq",
            ),
            Output("utilization", "This force over the strength without shear steel.", "percent", "η_u"),
            Output("capacity", "Punching strength without shear steel.", "kN", "F_u"),
            Output("raise_factor", "Equivalent force over the punching force.", "1", "k_F"),
            Output("moment_stress", "Largest shear stress from the moments.", "MPa", "τ_max"),
            Output("perimeter", "Perimeter at half the effective depth from the column.", "mm", "u_m"),
            Output("share", "Part of the moment that goes through shear.", "1", "α_0"),
            Output("inertia", "Moment section of the perimeter along column_depth.", "mm**4", "I_c"),
            Output("near_distance", "Distance from its centre to the side inside the slab.", "mm", "a_1"),
            Output("far_distance", "Distance from its centre to the opposite side.", "mm", "a_2"),
            Output("offset", "Distance from the axis of the column to this centre.", "mm", "e_g"),
            Output(
                "side", "Side with the largest stress along column_depth: 1 inside the slab, 2 opposite.", "1", "k_s"
            ),
            Output("cross_share", "Part that goes through shear along column_width.", "1", "α_c"),
            Output("cross_inertia", "Moment section along column_width.", "mm**4", "I_x"),
            Output(
                "cross_offset", "Distance from the axis of the column to the centre along column_width.", "mm", "e_x"
            ),
        ),
        formulas=(
            "F_eq = F_l + τ_max·u_m·h_0, η_u = F_eq/F_u",
            "τ_max = largest value of α_0·(M − F_l·e_g)·a_1/I_c and α_0·(F_l·e_g − M)·a_2/I_c, plus the same along column_width",
            "α_0 = 1 − 1/(1 + 2/3·√(a_t/a_m))",
            "a_t = h_c + h_0, at a free edge behind the column h_c + h_0/2; a_m = b_c + h_0, at a free edge beside it b_c + h_0/2",
            "inside: I_c = h_0·a_t³/6 + 2·h_0·a_m·(a_t/2)², a_1 = a_2 = a_t/2, e_g = 0",
            "edge: I_c = h_0·a_t³/6 + h_0·a_m·a_1² + 2·h_0·a_t·(a_t/2 − a_1)², a_1 = a_t²/(a_m + 2·a_t), a_2 = a_t − a_1, e_g = a_2 − h_c/2",
            "edge, along the edge: I_c = h_0·a_t³/12 + 2·h_0·a_m·(a_t/2)², a_1 = a_2 = a_t/2, e_g = 0",
            "corner: I_c = h_0·a_t³/12 + h_0·a_m·a_1² + h_0·a_t·(a_t/2 − a_1)², a_1 = a_t²/(2·(a_m + a_t)), a_2 = a_t − a_1, e_g = a_2 − h_c/2",
            "F_u = 0.7·β_h·f_t·η·u_m·h_0 as in R-3301",
        ),
        assumptions=(
            "A part of the moment goes through shear on the perimeter, with a stress that grows in a straight line from its centre. Bending of the slab takes the rest.",
            "At an edge or a corner the faces of the column are flush with the edge of the slab.",
            "With two moments the largest stresses of both directions are added, on the safe side.",
        ),
        limitations=(
            SCOPE,
            "Check every load combination: the largest force and the largest moment often come from different ones.",
            "Bars in the slab near the column have to carry the part of the moment that goes through bending.",
            "In an earthquake the moment has to be raised first (11.9.3).",
            "Openings beside the column are not covered.",
        ),
        sources=(
            gb50010("6.5.6 and Appendix F, F.0.1 to F.0.3", "Equivalent force and the values of the perimeter."),
            gb50010("6.5.1", "Punching strength without shear steel."),
        ),
        related=(
            "mechanical/R-3301",
            "mechanical/R-3302",
            "mechanical/R-3209",
        ),
        formula=_formula,
    )
)
