"""mechanical/R-3310 — Punching of a slab with headed studs or a steel shearhead (JGJ 92)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    SCOPE,
    gb50010,
)
from ._prestress import (
    jgj92,
)
from ._slab import HEAD, check_place, perimeter, punching_factors

CALC_ID = "mechanical/R-3310"


def _formula(v, ctx):
    b, h, round_ = check_place(v, CALC_ID)
    h0, place = v["effective_depth"], v["place"]
    ft, force, push = CONCRETE[v["concrete"]][1], v["force"] * 1000.0, v["prestress"]
    if push > 0.0 and not 1.0 <= push <= 3.5:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the mean prestress must lie between 1.0 and 3.5 MPa.",
            hint="Leave it out if it is lower.",
        )
    around = perimeter(place, b, h, h0 / 2.0, round_)
    eta = min(punching_factors(place, b, h, round_, h0, around))
    limit = 1.2 * ft * eta * around * h0
    plain = (0.7 * ft + 0.25 * push) * eta * around * h0
    result = {"plain_capacity": plain / 1000.0, "limit": limit / 1000.0, "perimeter": around, "factor": eta}
    if force > limit * (1.0 + 1e-9):
        ctx.warn(
            "slab_too_thin",
            "The slab is too thin for this force, whatever steel it has. Make it thicker or add a column head.",
        )
    if v["kind"] == "studs":
        names = ("stud_diameter", "studs_per_ring", "ring_spacing")
        missing = [name for name in names if v[name] is None]
        if missing:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: studs need {', '.join(missing)}.",
                hint="One ring is all studs at the same distance from the column.",
            )
        spacing = v["ring_spacing"]
        area = v["studs_per_ring"] * math.pi * v["stud_diameter"] ** 2 / 4.0
        concrete = (0.5 * ft + 0.25 * push) * eta * around * h0
        steel = 0.8 * h0 / spacing * min(v["stud_strength"], 360.0) * area
        inside = min(concrete + steel, limit)
        zone = v["zone_length"] if v["zone_length"] is not None else 1.5 * h0
        outer = perimeter(place, b, h, zone + h0 / 2.0, round_)
        far = min(punching_factors(place, b, h, round_, h0, outer))
        outside = (0.7 * ft + 0.25 * push) * far * outer * h0
        if v["thickness"] < 150.0:
            ctx.warn("thin_slab", "Studs need a slab of at least 150 mm (5.3.20).")
        if spacing > 0.5 * h0 * (1.0 + 1e-9):
            ctx.warn(
                "wide_rings", "The rings of studs must not be more than half of the effective depth apart (5.3.20)."
            )
        if zone < 1.5 * h0 * (1.0 - 1e-9):
            ctx.warn(
                "short_zone", "The studs must reach at least 1.5 times the effective depth from the column (5.3.20)."
            )
        result.update(
            {
                "stud_share": steel / 1000.0,
                "ring_area": area,
                "head_area": 10.0 * math.pi * v["stud_diameter"] ** 2 / 4.0,
                "largest_first_distance": 0.35 * h0,
                "outer_capacity": outside / 1000.0,
                "outer_perimeter": outer,
            }
        )
        capacity = min(inside, outside)
        if outside < inside and force > outside * (1.0 + 1e-9):
            ctx.warn("zone_too_short", "The slab punches outside the studs. Lead them further out.")
    else:
        if place != "inner" or round_ or abs(b - h) > 1e-9 * b:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the rules for the arms of a shearhead are for square inner columns.",
                hint="Choose place inner and give both sides of the column alike.",
            )
        names = ("arm_height", "arm_modulus", "arm_strength", "stiffness_ratio")
        missing = [name for name in names if v[name] is None]
        if missing:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a shearhead needs {', '.join(missing)}.",
                hint="The arms are rolled or welded steel sections in the slab.",
            )
        if v["arm_height"] >= v["thickness"]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the steel arm is as high as the slab.",
                hint="The arms lie inside the slab.",
            )
        ratio = v["stiffness_ratio"]
        if ratio < 0.15 * (1.0 - 1e-9):
            ctx.warn(
                "arms_too_soft", "The arms need at least 0.15 of the stiffness of the cracked slab strip (5.3.22)."
            )
        needed = max(force / (0.6 * ft * eta * h0), around)
        arm = max(needed / (3.0 * math.sqrt(2.0)) - b / 6.0, b / 2.0)
        root_moment = force / 8.0 * (v["arm_height"] + ratio * (arm - b / 2.0))
        bend = v["arm_modulus"] * v["arm_strength"]
        if root_moment > bend * (1.0 + 1e-9):
            ctx.warn(
                "arms_too_weak", "The arms are too weak in bending at the face of the column. Use a stronger section."
            )
        capacity = limit
        result.update(
            {
                "arm_length": arm,
                "needed_perimeter": needed,
                "root_moment": root_moment / 1e6,
                "arm_utilization": 100.0 * root_moment / bend,
                "least_web": v["arm_height"] / 70.0,
            }
        )
    result.update({"capacity": capacity / 1000.0, "utilization": 100.0 * force / capacity})
    if v["kind"] == "studs" and force > capacity * (1.0 + 1e-9) and force <= limit and capacity == inside:
        ctx.warn("too_few_studs", "The studs are too weak for this force.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Punching of a slab with headed studs or a steel shearhead (JGJ 92)",
        version="1.0.0",
        summary="Punching strength of a flat slab at a column with headed studs or with a steel shearhead in the slab, inside and outside the steel, with the rules for the layout, to JGJ 92, 5.3.18 to 5.3.24.",
        keywords=(
            "punching",
            "headed studs",
            "shear studs",
            "shearhead",
            "flat slab",
            "column",
            "prestressed slab",
            "冲切",
            "抗冲切锚栓",
            "栓钉",
            "型钢剪力架",
            "板柱节点",
            "无粘结预应力",
            "JGJ 92",
        ),
        inputs=(
            Param(
                "kind",
                "studs: headed studs in rings around the column. shearhead: a cross of steel sections in the slab with four arms.",
                kind="choice",
                choices=("studs", "shearhead"),
            ),
            positive(
                "force", "Punching force, or the equivalent force with a moment (mechanical/R-3303).", "kN", "F_l"
            ),
            *HEAD,
            positive("thickness", "Thickness of the slab.", "mm", "h"),
            positive("effective_depth", "Effective depth, mean of the two layers of bars.", "mm", "h_0"),
            CONCRETE_GRADE,
            zero(
                "prestress",
                "Mean compression from prestress over the perimeter, 1.0 to 3.5 MPa.",
                "MPa",
                "σ_pcm",
                "no prestress",
            ),
            positive("stud_diameter", "studs: diameter of a stud.", "mm", "d", False),
            Param(
                "studs_per_ring",
                "studs: number of studs in one ring around the column.",
                whole=True,
                unit="1",
                symbol="n_s",
                hard_min=1.0,
                required=False,
            ),
            positive("ring_spacing", "studs: distance from ring to ring.", "mm", "s", False),
            Param(
                "stud_strength",
                "studs: design strength of the studs. At most 360 MPa counts.",
                unit="MPa",
                symbol="f_yv",
                default=360.0,
                default_reason="HRB400",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive(
                "zone_length",
                "studs: distance from the face of the column to the last ring. Left out: 1.5·h_0.",
                "mm",
                "l_z",
                False,
            ),
            positive("arm_height", "shearhead: height of the steel section of an arm.", "mm", "h_a", False),
            positive("arm_modulus", "shearhead: section modulus of an arm at its tension edge.", "mm**3", "W", False),
            positive("arm_strength", "shearhead: design strength of the steel (GB 50017).", "MPa", "f", False),
            positive(
                "stiffness_ratio",
                "shearhead: stiffness E_a·I_a of an arm over that of the cracked slab strip of width b_c + h_0.",
                "1",
                "α_a",
                False,
            ),
        ),
        outputs=(
            Output("capacity", "Punching strength with the steel.", "kN", "F_u"),
            Output("utilization", "Force over strength.", "percent", "η"),
            Output("plain_capacity", "Strength of the slab without the steel.", "kN", "F_1"),
            Output("limit", "Limit of the slab with any steel.", "kN", "F_max"),
            Output("stud_share", "Part of the studs.", "kN", "F_s"),
            Output("ring_area", "Area of the studs in one ring.", "mm**2", "A_sv"),
            Output("head_area", "Smallest area of the head of a stud.", "mm**2", "A_h"),
            Output(
                "largest_first_distance",
                "Largest distance from the column to the first ring. The smallest is 50 mm.",
                "mm",
                "s_0",
            ),
            Output("outer_capacity", "Strength outside the studs.", "kN", "F_o"),
            Output("outer_perimeter", "Perimeter outside the studs.", "mm", "u_o"),
            Output("arm_length", "Length of an arm from the centre of the column.", "mm", "l_a"),
            Output("needed_perimeter", "Perimeter that the arms must reach.", "mm", "u_de"),
            Output("root_moment", "Moment in an arm at the face of the column.", "kN*m", "M_de"),
            Output("arm_utilization", "Moment over the bending strength of the arm.", "percent", "η_a"),
            Output("least_web", "Smallest web thickness of the arm.", "mm", "t_w"),
            Output("perimeter", "Perimeter at h_0/2 from the column.", "mm", "u_m"),
            Output("factor", "Factor of the perimeter, the smaller of η_1 and η_2.", "1", "η_u"),
        ),
        formulas=(
            "F_1 = (0.7·f_t + 0.25·σ_pcm)·η_u·u_m·h_0",
            "η_u = min(0.4 + 1.2/β_s, 0.5 + α_s·h_0/(4·u_m)), 2 ≤ β_s ≤ 4, α_s = 40, 30 or 20",
            "F_max = 1.2·f_t·η_u·u_m·h_0",
            "Studs: F_u = min[(0.5·f_t + 0.25·σ_pcm)·η_u·u_m·h_0 + F_s, F_max, F_o], F_s = 0.8·(h_0/s)·f_yv·A_sv",
            "F_o = (0.7·f_t + 0.25·σ_pcm)·η_u·u_o·h_0 at h_0/2 outside the last ring, with η_u for u_o",
            "A_h = 10·π·d²/4; 50 mm ≤ s_0 ≤ 0.35·h_0; s ≤ 0.5·h_0",
            "Shearhead: F_u = F_max, u_de = max[F_l/(0.6·f_t·η_u·h_0), u_m]",
            "l_a = u_de/(3·√2) − b_c/6 ≥ b_c/2",
            "M_de = F_l/(2·n)·[h_a + α_a·(l_a − h_c/2)] with n = 4 and h_c = b_c, M_de ≤ W·f",
            "t_w = h_a/70",
        ),
        assumptions=(
            "The force is spread evenly around the column. A moment must be in the equivalent force.",
            "In a slab without prestress the terms with the prestress are zero.",
        ),
        limitations=(
            SCOPE,
            "Follows JGJ 92-2016. No newer edition was found in December 2026; check before use.",
            "The distance between studs along the side of a column must not be above 2·h_0, and the plates at the ends of the studs at least half a stud diameter thick (5.3.20).",
            "All flanges in compression of the arms must lie within 0.3·h_0 of the compressed face of the slab (5.3.21).",
            "The outer perimeter runs parallel to the column with sharp corners, as in the other punching calculations of this group. With studs only on a cross, the real perimeter is shorter.",
        ),
        sources=(
            jgj92("5.3.18 to 5.3.20", "Studs."),
            jgj92("5.3.21 to 5.3.24", "Shearhead."),
            gb50010("6.5.1", "Factors of the perimeter."),
        ),
        related=(
            "mechanical/R-3301",
            "mechanical/R-3302",
            "mechanical/R-3303",
        ),
        formula=_formula,
    )
)
