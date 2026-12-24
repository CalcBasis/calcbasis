"""mechanical/R-6101 — Punching force of a flat slab joint in an earthquake (GB/T 50010)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import positive
from ..loads._gb_seismic_sources import gb50011
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    gb50010,
)
from ._slab import COLUMN, PLACE, perimeter, punching_factors, section_moment
from ._wall import GAMMA

CALC_ID = "mechanical/R-6101"
RAISE = {"one": 1.7, "two": 1.5, "three": 1.3}


def _formula(v, ctx):
    b, h = v["column_width"], v["column_depth"]
    h0, place, force = v["effective_depth"], v["place"], v["force"] * 1000.0
    around = perimeter(place, b, h, h0 / 2.0)
    deep = section_moment(h, b, h0, place != "inner", place == "corner")
    wide = section_moment(b, h, h0, place == "corner", place != "inner")

    def stress(part, moment):
        near = part["share"] * (moment - force * part["offset"]) * part["near"] / part["inertia"]
        return max(near, part["share"] * (force * part["offset"] - moment) * part["far"] / part["inertia"])

    extra = stress(deep, v["moment"] * 1e6) + stress(wide, v["cross_moment"] * 1e6)
    raise_ = RAISE[v["seismic_grade"]]
    total = force + raise_ * extra * around * h0
    factors = punching_factors(place, b, h, False, h0, around)
    limit = 1.2 * CONCRETE[v["concrete"]][1] * min(factors) * around * h0 / GAMMA
    if total > limit * (1.0 + 1e-9):
        ctx.warn(
            "slab_too_thin",
            "The slab is too thin for this force, whatever steel it has. Make it thicker or add a column head.",
        )
    result = {
        "equivalent_force": total / 1000.0,
        "moment_part": raise_ * extra * around * h0 / 1000.0,
        "moment_factor": raise_,
        "section_limit": limit / 1000.0,
        "utilization": 100.0 * total / limit,
        "moment_stress": extra,
        "perimeter": around,
        "share": deep["share"],
        "inertia": deep["inertia"],
        "offset": deep["offset"],
    }
    if v["cross_moment"] != 0.0 or place == "corner":
        result.update({"cross_share": wide["share"], "cross_inertia": wide["inertia"]})
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Punching force of a flat slab joint in an earthquake (GB/T 50010)",
        version="1.0.0",
        summary="Equivalent punching force of a joint between a flat slab and a column, with the raised moment of an earthquake, to GB/T 50010, 11.9.3 and Annex F.",
        keywords=(
            "punching shear",
            "flat slab",
            "unbalanced moment",
            "earthquake",
            "slab-column joint",
            "GB 50010",
            "板柱节点",
            "不平衡弯矩",
            "等效集中反力",
            "冲切",
            "地震组合",
        ),
        inputs=(
            positive(
                "force",
                "Design punching force of the load combination with the earthquake: change of the axial force in the column over the floor, less the load on the slab inside the cone.",
                "kN",
                "F_l",
            ),
            Param(
                "moment",
                "Moment between slab and column along column_depth with the earthquake. Positive if it presses on the side inside the slab.",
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
            Param(
                "seismic_grade", "Seismic grade of the flat slab frame.", kind="choice", choices=("one", "two", "three")
            ),
            *COLUMN,
            PLACE,
            positive("effective_depth", "Mean effective depth of the two layers of bars.", "mm", "h_0"),
            CONCRETE_GRADE,
        ),
        outputs=(
            Output("equivalent_force", "Equivalent punching force.", "kN", "F_eq"),
            Output("moment_part", "Part of the moment, with its factor.", "kN", "F_M"),
            Output("moment_factor", "Seismic factor on the part of the moment.", "1", "k_E"),
            Output("section_limit", "Largest punching force of a slab with shear steel.", "kN", "F_max"),
            Output("utilization", "Equivalent force over this limit.", "percent", "η"),
            Output("moment_stress", "Largest shear stress from the moments, without the factor.", "MPa", "τ"),
            Output("perimeter", "Critical perimeter.", "mm", "u_m"),
            Output("share", "Share of the moment that goes into shear.", "1", "α_0"),
            Output("inertia", "Moment of inertia of the critical section.", "mm**4", "I_c"),
            Output(
                "offset", "Distance between the axis of the column and the centre of the critical section.", "mm", "e_g"
            ),
            Output("cross_share", "Share for the other direction.", "1", "α_0c"),
            Output("cross_inertia", "Moment of inertia for the other direction.", "mm**4", "I_cc"),
        ),
        formulas=(
            "F_eq = F_l + F_M",
            "F_M = k_E·τ·u_m·h_0, k_E = 1.7, 1.5, 1.3 for grade one, two, three",
            "τ = α_0·M_unb·a/I_c, both directions added",
            "M_unb = M − F_l·e_g, a: distance of the face from the centre of the section",
            "α_0 = 1 − 1/(1 + (2/3)·√(a_t/a_m))",
            "F_max = 1.2·f_t·η_p·u_m·h_0/γ_RE, γ_RE = 0.85",
            "η = F_eq/F_max",
        ),
        assumptions=(
            "The shear stress from the moment grows evenly from the centre of the critical section (Annex F).",
        ),
        limitations=(
            SCOPE,
            "For rectangular columns without openings beside them.",
            "F_max is only the upper limit. Work out the stirrups or studs with R-6102 from F_eq.",
            "At edge and corner columns with a free slab edge the moment that turns the other way can govern. Check both signs.",
        ),
        sources=(
            gb50010("11.9.3", "Equivalent force with an earthquake."),
            gb50010("F.0.1 to F.0.5", "Punching with a moment."),
            gb50010("11.9.4", "Upper limit."),
            gb50011("6.6.3", "The same seismic factors."),
        ),
        related=(
            "mechanical/R-6102",
            "mechanical/R-3303",
            "mechanical/R-5307",
        ),
        formula=_formula,
    )
)
