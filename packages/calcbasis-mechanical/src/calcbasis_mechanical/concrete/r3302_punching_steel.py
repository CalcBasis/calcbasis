"""mechanical/R-3302 — Punching of a slab with stirrups or bent bars (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, punching_depth_factor, zero
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    STEEL,
    STIRRUP_STEEL,
    gb50010,
    stirrup_strength,
)
from ._slab import (
    HEAD,
    check_place,
    perimeter,
    punching_factors,
)

CALC_ID = "mechanical/R-3302"


def _formula(v, ctx):
    b, h, round_ = check_place(v, CALC_ID)
    h0, place = v["effective_depth"], v["place"]
    ft = CONCRETE[v["concrete"]][1]
    whole = perimeter(place, b, h, h0 / 2.0, round_)
    around = whole
    one, two = punching_factors(place, b, h, round_, h0, around)
    eta = min(one, two)
    push = v["prestress"]
    if push > 0.0 and not 1.0 <= push <= 3.5:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the mean prestress must lie between 1.0 and 3.5 MPa.",
            hint="Leave it out if it is lower.",
        )
    fyv, fy = stirrup_strength(v["stirrup_steel"]), min(STEEL[v["steel"]][1], 360.0)
    plain = (0.5 * ft + 0.25 * push) * eta * around * h0
    limit = 1.2 * ft * eta * around * h0
    bent = 0.8 * fy * v["bent_area"] * math.sin(math.radians(v["bent_angle"]))
    force = v["force"] * 1000.0
    needed = max(force - plain - bent, 0.0) / (0.8 * fyv)
    area = v["stirrup_area"] if v["stirrup_area"] is not None else needed
    capacity = min(plain + bent + 0.8 * fyv * area, limit)
    zone = v["zone_length"] if v["zone_length"] is not None else 1.5 * h0
    outside = perimeter(place, b, h, zone + h0 / 2.0, round_)
    far = min(punching_factors(place, b, h, round_, h0, outside))
    outer = (0.7 * punching_depth_factor(v["thickness"]) * ft + 0.25 * push) * far * outside * h0
    if force > limit * (1.0 + 1e-9):
        ctx.warn(
            "slab_too_thin",
            "The slab is too thin for this force, whatever steel it has. Make it thicker or add a column head.",
        )
    elif force > capacity * (1.0 + 1e-9):
        ctx.warn("too_little_steel", f"The cone needs {needed:.4g} mm² of stirrups.")
    if force > outer * (1.0 + 1e-9):
        ctx.warn("zone_too_short", "The slab punches outside the zone with steel. Lead the stirrups further out.")
    if v["thickness"] < 150.0:
        ctx.warn("thin_slab", "Shear steel needs a slab of at least 150 mm.")
    if zone < 1.5 * h0 * (1.0 - 1e-9):
        ctx.warn(
            "short_zone", "The steel must reach at least 1.5 times the effective depth from the face of the column."
        )
    return {
        "capacity": capacity / 1000.0,
        "utilization": 100.0 * force / capacity,
        "stirrups_needed": needed,
        "concrete_share": plain / 1000.0,
        "steel_share": (bent + 0.8 * fyv * area) / 1000.0,
        "limit": limit / 1000.0,
        "outer_capacity": outer / 1000.0,
        "outer_utilization": 100.0 * force / outer,
        "perimeter": around,
        "outer_perimeter": outside,
        "factor": eta,
        "largest_spacing": min(h0 / 3.0, 100.0),
        "least_zone": 1.5 * h0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Punching of a slab with stirrups or bent bars (GB/T 50010)",
        version="1.0.0",
        summary="Punching strength of a concrete slab with stirrups or bent bars around the column, the stirrups that are needed, and the check beyond the zone with this steel, to GB/T 50010, 6.5.3, 6.5.4 and 9.1.11.",
        keywords=(
            "punching reinforcement",
            "shear stirrups slab",
            "bent-up bars",
            "flat slab",
            "punching shear",
            "抗冲切钢筋",
            "抗冲切箍筋",
            "弯起钢筋",
            "板柱节点",
            "受冲切承载力",
            "配箍筋板",
            "GB 50010",
        ),
        inputs=(
            positive(
                "force",
                "Punching force: change of the axial force in the column over the floor, less the load on the slab inside the cone. With a moment take the result of R-3303.",
                "kN",
                "F_l",
            ),
            *HEAD,
            positive("thickness", "Thickness of the slab.", "mm", "h"),
            positive("effective_depth", "Mean effective depth of the two layers of bars.", "mm", "h_0"),
            CONCRETE_GRADE,
            zero(
                "prestress",
                "Mean compression of the concrete from prestress in the two directions.",
                "MPa",
                "σ_pc",
                "a slab without prestress",
            ),
            STIRRUP_STEEL,
            positive(
                "stirrup_area",
                "Area of all stirrup legs that the cone of 45° cuts, all sides together. Left out: the needed area.",
                "mm**2",
                "A_sv",
                False,
            ),
            zero("bent_area", "Area of all bent bars that the cone cuts.", "mm**2", "A_sb", "no bent bars"),
            Param(
                "steel",
                "Grade of the bent bars. At most 360 MPa count.",
                kind="choice",
                choices=tuple(STEEL),
                default="HRB400",
                default_reason="the usual grade",
            ),
            Param(
                "bent_angle",
                "Slope of the bent bars.",
                unit="deg",
                symbol="α",
                default=45.0,
                default_reason="the steepest slope that is allowed",
                hard_min=30.0,
                hard_max=45.0,
            ),
            positive(
                "zone_length",
                "Distance from the face of the column to the last row of stirrups. Left out: the least one.",
                "mm",
                "l_z",
                False,
            ),
        ),
        outputs=(
            Output("capacity", "Punching strength with the steel.", "kN", "F_u"),
            Output("utilization", "Punching force over this strength.", "percent", "η_u"),
            Output("stirrups_needed", "Stirrup legs that the cone has to cut.", "mm**2", "A_n"),
            Output("concrete_share", "Part of the concrete.", "kN", "F_c"),
            Output("steel_share", "Part of the steel.", "kN", "F_s"),
            Output("limit", "Largest force for this slab with any steel.", "kN", "F_max"),
            Output("outer_capacity", "Punching strength outside the zone with steel.", "kN", "F_o"),
            Output("outer_utilization", "Punching force over the strength outside.", "percent", "η_o"),
            Output("perimeter", "Perimeter at half the effective depth from the column.", "mm", "u_m"),
            Output("outer_perimeter", "Perimeter at half the effective depth beyond the zone with steel.", "mm", "u_o"),
            Output("factor", "Factor for shape and size at the column.", "1", "η"),
            Output("largest_spacing", "Largest spacing of the stirrups.", "mm", "s_max"),
            Output("least_zone", "Least length of the zone with steel.", "mm", "l_n"),
        ),
        formulas=(
            "F_u = min(F_c + F_s, F_max), η_u = F_l/F_u",
            "F_c = (0.5·f_t + 0.25·σ_pc)·η·u_m·h_0, F_max = 1.2·f_t·η·u_m·h_0",
            "F_s = 0.8·f_yv·A_sv + 0.8·f_y·A_sb·sin α",
            "A_n = (F_l − F_c − 0.8·f_y·A_sb·sin α)/(0.8·f_yv)",
            "F_o = (0.7·β_h·f_t + 0.25·σ_pc)·η_o1·u_o·h_0, η_o = F_l/F_o; η, u_m and β_h as in R-3301, η_o1 with u_o",
            "inside: u_o = 2·(b_c + h_c) + 8·(l_z + h_0/2); edge: b_c + 2·h_c + 4·(l_z + h_0/2); corner: b_c + h_c + 2·(l_z + h_0/2)",
            "s_max = min(h_0/3, 100 mm), l_n = 1.5·h_0",
        ),
        assumptions=(
            "The slab breaks on a cone of 45° around the column, or on a second one outside the zone with steel.",
            "At an edge or a corner the faces of the column are flush with the edge of the slab.",
        ),
        limitations=(
            SCOPE,
            "Openings beside the column are not covered; take their part off by hand (R-3301).",
            "A moment between slab and column raises the stress on one side: use R-3303 first.",
            "Stirrups are closed and at least 6 mm thick. Bent bars are at least 12 mm thick, at least three in each direction, and cross the cone between 1/2 and 2/3 of the thickness from the column.",
            "The strength outside takes the perimeter with square corners; studs in the shape of a cross need their own perimeter.",
        ),
        sources=(
            gb50010("6.5.3 and 6.5.4", "Strength with stirrups and bent bars, and the check outside."),
            gb50010("9.1.11, Figure 9.1.11", "Thickness, spacing and length of the zone with steel."),
            gb50010("4.2.3", "Shear and punching steel counts with at most 360 MPa."),
        ),
        related=(
            "mechanical/R-3301",
            "mechanical/R-3303",
            "mechanical/R-3209",
        ),
        formula=_formula,
    )
)
