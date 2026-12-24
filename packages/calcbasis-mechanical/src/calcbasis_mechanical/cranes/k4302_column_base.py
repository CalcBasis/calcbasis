"""mechanical/K-4302 — anchor bolts and base plate of a jib crane column."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import STATICS, optional_zero, positive

CALC_ID = "mechanical/K-4302"


def _formula(v, ctx):
    count, ring = v["bolts"], v["bolt_circle"] / 2000.0  # m
    if abs(count - round(count)) > 1e-9:
        raise CalcError("invalid_value", f"{CALC_ID}: bolts must be a whole number.", hint="Enter 4, 6, 8 and so on.")
    share = 2.0 * v["moment"] / (count * ring)
    down = v["axial_force"] / count
    pull, push = share - down, share + down
    shear = v["horizontal_force"] / count + v["torque"] / (count * ring)
    result = {"bolt_pull": pull, "bolt_push": push, "bolt_shear": shear}
    if v["stress_area"] is not None:
        result["bolt_stress"] = max(pull, push) * 1000.0 / v["stress_area"]
    if v["allowable_pull"] is not None and v["allowable_shear"] is not None:
        used = math.hypot(max(pull, 0.0) / v["allowable_pull"], shear / v["allowable_shear"])
        result["bolt_utilization"] = 100.0 * used
        if used > 1.0 + 1e-9:
            ctx.warn("bolts_overloaded", "Pull and shear together are above the limits of a bolt.")
    if v["column_diameter"] is not None:
        arm = v["bolt_circle"] / 2.0 - v["column_diameter"] / 2.0  # mm
        if arm <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the bolts lie inside the column.",
                hint="Check bolt_circle and column_diameter.",
            )
        strip = math.pi * v["column_diameter"] / count
        bend = max(abs(pull), push) * arm  # kN·mm
        result["plate_arm"] = arm
        result["strip_width"] = strip
        if v["plate_thickness"] is not None:
            stress = 6000.0 * bend / (strip * v["plate_thickness"] ** 2)
            result["plate_stress"] = stress
            if v["allowable_stress"] is not None and stress > v["allowable_stress"] * (1.0 + 1e-9):
                ctx.warn("plate_too_thin", "The bending stress in the plate is above the allowable stress.")
        if v["allowable_stress"] is not None:
            result["needed_thickness"] = math.sqrt(6000.0 * bend / (strip * v["allowable_stress"]))
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Jib crane column base: anchor bolts and plate",
        version="1.0.0",
        summary="Pull, push and shear of the anchor bolts on a circle below a jib crane column, for a jib that can point in any direction, and the bending of the base plate.",
        keywords=(
            "jib crane anchor bolts",
            "column base plate bolt circle",
            "pillar crane foundation bolts",
            "anchor bolt tension moment",
            "悬臂吊 地脚螺栓 受力",
            "立柱 底板 厚度 螺栓圆",
            "柱脚 地脚螺栓 拉力",
        ),
        inputs=(
            positive("moment", "Moment at the foot of the column.", "kN*m", "M"),
            optional_zero(
                "axial_force", "Weight of crane and load.", "kN", "N", "left out, on the safe side for the pull"
            ),
            optional_zero("horizontal_force", "Horizontal force at the foot.", "kN", "H", "none"),
            optional_zero("torque", "Torque about the column, from slewing.", "kN*m", "T", "none"),
            Param("bolts", "Number of bolts, evenly spaced on the circle.", symbol="n", hard_min=3.0, hard_max=60.0),
            positive("bolt_circle", "Diameter of the bolt circle.", "mm", "D"),
            positive("stress_area", "Tensile stress area of one bolt.", "mm**2", "A_s", required=False),
            positive("allowable_pull", "Allowable pull of one anchor in the concrete.", "kN", "F_a", required=False),
            positive("allowable_shear", "Allowable shear force of one anchor.", "kN", "V_a", required=False),
            positive("column_diameter", "Outer diameter of the column.", "mm", "d_c", required=False),
            positive("plate_thickness", "Thickness of the base plate.", "mm", "t", required=False),
            positive("allowable_stress", "Allowable bending stress of the plate.", "MPa", "σ_a", required=False),
        ),
        outputs=(
            Output("bolt_pull", "Largest pull in a bolt. Negative: no bolt is pulled.", "kN", "F_t"),
            Output("bolt_push", "Largest push on a bolt, when the plate stands on nuts.", "kN", "F_c"),
            Output("bolt_shear", "Shear force of a bolt.", "kN", "V"),
            Output("bolt_stress", "Largest stress in a bolt.", "MPa", "σ_b"),
            Output("bolt_utilization", "Pull and shear together.", "percent", "U"),
            Output("plate_arm", "Distance from bolt to column.", "mm", "c"),
            Output("strip_width", "Width of the plate strip that carries one bolt.", "mm", "w"),
            Output("plate_stress", "Bending stress in the plate at the column.", "MPa", "σ"),
            Output("needed_thickness", "Plate thickness needed.", "mm", "t_req"),
        ),
        formulas=(
            "F_t = 4·M/(n·D) − N/n, F_c = 4·M/(n·D) + N/n",
            "V = H/n + 2·T/(n·D)",
            "U = √[(F_t/F_a)² + (V/V_a)²]",
            "c = (D − d_c)/2, w = π·d_c/n",
            "σ = 6·F·c/(w·t²), t_req = √(6·F·c/(w·σ_a)), F is the larger of F_t and F_c",
        ),
        assumptions=(
            "The plate is stiff and stands on nuts, so the bolts alone carry pull and push. With good grout the push goes into the concrete, and the pull becomes a little smaller.",
            "One bolt lies in the direction of the jib. This is the worst case.",
            "Each bolt bends its own strip of the plate, as wide as its share of the column. Ribs help and are left out.",
        ),
        limitations=(
            "Loads that change often need a check of the bolts against fatigue and a pretension.",
            "The anchors in the concrete, the weld at the column and the foundation block need their own check.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-4301", "mechanical/K-4305", "mechanical/K-5001", "mechanical/K-7002"),
        formula=_formula,
    )
)
