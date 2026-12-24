"""mechanical/R-6102 — Punching of a flat slab with stirrups or studs in an earthquake (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import positive, zero
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    STIRRUP_STEEL,
    gb50010,
    stirrup_strength,
)
from ._slab import HEAD, check_place, perimeter, punching_factors
from ._wall import GAMMA

CALC_ID = "mechanical/R-6102"


def _formula(v, ctx):
    b, h, round_ = check_place(v, CALC_ID)
    h0, place = v["effective_depth"], v["place"]
    ft, push = CONCRETE[v["concrete"]][1], v["prestress"]
    if push > 0.0 and not 1.0 <= push <= 3.5:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the mean prestress must lie between 1.0 and 3.5 MPa.",
            hint="Leave it out if it is lower.",
        )
    around = perimeter(place, b, h, h0 / 2.0, round_)
    eta = min(punching_factors(place, b, h, round_, h0, around))
    fyv = stirrup_strength(v["stirrup_steel"])
    force = v["force"] * 1000.0
    limit = 1.2 * ft * eta * around * h0 / GAMMA
    plain = (0.3 * ft + 0.15 * push) * eta * around * h0 / GAMMA
    needed = max(force - plain, 0.0) * GAMMA / (0.8 * fyv)
    area = v["steel_area"] if v["steel_area"] is not None else needed
    capacity = min(plain + 0.8 * fyv * area / GAMMA, limit)
    zone = v["zone_length"] if v["zone_length"] is not None else 1.5 * h0
    outside = perimeter(place, b, h, zone + h0 / 2.0, round_)
    far = min(punching_factors(place, b, h, round_, h0, outside))
    outer = (0.42 * ft + 0.15 * push) * far * outside * h0 / GAMMA
    if v["thickness"] < 150.0:
        ctx.warn("below_150_mm", "A slab with stirrups or studs should be at least 150 mm thick (6.5.3).")
    if force > limit * (1.0 + 1e-9):
        ctx.warn(
            "slab_too_thin",
            "The slab is too thin for this force, whatever steel it has. Make it thicker or add a column head.",
        )
    elif force > capacity * (1.0 + 1e-9):
        ctx.warn("too_little_steel", f"The cone needs {needed:.4g} mm² of stirrups or studs.")
    if force > outer * (1.0 + 1e-9):
        ctx.warn("zone_too_short", "The slab punches outside the zone with steel. Lead the steel further out.")
    return {
        "capacity": capacity / 1000.0,
        "utilization": 100.0 * force / capacity,
        "needed_steel": needed,
        "concrete_part": plain / 1000.0,
        "section_limit": limit / 1000.0,
        "outer_capacity": outer / 1000.0,
        "outer_utilization": 100.0 * force / outer,
        "perimeter": around,
        "outer_perimeter": outside,
        "factor": eta,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Punching of a flat slab with stirrups or studs in an earthquake (GB/T 50010)",
        version="1.0.0",
        summary="Punching strength of a joint between a flat slab and a column with stirrups or studs in an earthquake, and the steel that it needs, to GB/T 50010, 11.9.4.",
        keywords=(
            "punching shear",
            "flat slab",
            "shear studs",
            "stirrups",
            "earthquake",
            "GB 50010",
            "板柱节点",
            "抗剪栓钉",
            "抗冲切箍筋",
            "受冲切承载力",
            "抗震",
        ),
        inputs=(
            positive("force", "Equivalent punching force with the earthquake, from R-6101.", "kN", "F_eq"),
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
                "steel_area",
                "Area of all stirrup legs or studs that the cone of 45° cuts, all sides together. Left out: the needed area.",
                "mm**2",
                "A_sv",
                False,
            ),
            positive(
                "zone_length",
                "Distance from the face of the column to the last row of steel. Left out: 1.5 times the effective depth.",
                "mm",
                "l_z",
                False,
            ),
        ),
        outputs=(
            Output("capacity", "Punching strength.", "kN", "F_u"),
            Output("utilization", "Force over the strength.", "percent", "η"),
            Output("needed_steel", "Stirrup legs or studs that the cone needs.", "mm**2", "A_req"),
            Output("concrete_part", "Part of the concrete.", "kN", "F_c"),
            Output("section_limit", "Largest punching force of the slab.", "kN", "F_max"),
            Output("outer_capacity", "Strength outside the zone with steel.", "kN", "F_o"),
            Output("outer_utilization", "Force over this strength.", "percent", "η_o"),
            Output("perimeter", "Critical perimeter at the column.", "mm", "u_m"),
            Output("outer_perimeter", "Critical perimeter outside the zone with steel.", "mm", "u_o"),
            Output("factor", "Factor for the shape of the column and the perimeter.", "1", "η_p"),
        ),
        formulas=(
            "F_max = 1.2·f_t·η_p·u_m·h_0/γ_RE, γ_RE = 0.85",
            "F_c = (0.3·f_t + 0.15·σ_pc)·η_p·u_m·h_0/γ_RE",
            "F_u = F_c + 0.8·f_yv·A_sv/γ_RE ≤ F_max",
            "A_req = (γ_RE·F_eq − γ_RE·F_c)/(0.8·f_yv)",
            "F_o = (0.42·f_t + 0.15·σ_pc)·η_p·u_o·h_0/γ_RE, η_p with u_o",
            "u_m at h_0/2 from the column, u_o at h_0/2 from the last row of steel",
            "η_p = min(0.4 + 1.2/β_s, 0.5 + α_s·h_0/(4·u))",
            "η = F_eq/F_u, η_o = F_eq/F_o",
        ),
        assumptions=(
            "The concrete gives less than without an earthquake, because load that changes its sign opens the cracks.",
        ),
        limitations=(
            SCOPE,
            "For slabs that are at least 150 mm thick.",
            "The spacing of the steel follows R-3302 for stirrups.",
            "At intensity 8 the joint should have a drop panel or a column head (11.9.2). Then check the punching at the column and at the edge of the head.",
        ),
        sources=(
            gb50010("11.9.4", "Limit, strength and the check outside the steel."),
            gb50010("6.5.1", "Factors and critical perimeter."),
        ),
        related=(
            "mechanical/R-6101",
            "mechanical/R-3302",
            "mechanical/R-6103",
        ),
        formula=_formula,
    )
)
