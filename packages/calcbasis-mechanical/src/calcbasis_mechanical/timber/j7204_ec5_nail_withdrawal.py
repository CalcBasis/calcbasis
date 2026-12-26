"""mechanical/J-7204 — nails in withdrawal and combined load (Eurocode 5)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_SCOPE, GAMMA_JOINT, K_MOD, RHO_K, en1995, missing, scope_error

CALC_ID = "mechanical/J-7204"


def _formula(v, ctx):
    smooth, diameter, length = v["nail"] == "smooth", v["diameter"], v["penetration"]
    relative = length / diameter
    least, full = (8.0, 12.0) if smooth else (6.0, 8.0)
    if relative <= least:
        raise scope_error(
            CALC_ID, f"the penetration must be more than {least:.0f} diameters to carry a pull.", "Use a longer nail."
        )
    if smooth:
        shank, head = 20e-6 * v["density"] ** 2, 70e-6 * v["density"] ** 2
        shank = shank if v["withdrawal_strength"] is None else v["withdrawal_strength"]
        head = head if v["head_strength"] is None else v["head_strength"]
        if v["head_side_thickness"] is None:
            raise missing(CALC_ID, "a smooth nail needs head_side_thickness.", "Give the thickness at the head.")
    else:
        shank, head = v["withdrawal_strength"], v["head_strength"]
        if shank is None or head is None:
            raise missing(
                CALC_ID, "a threaded nail needs withdrawal_strength and head_strength.", "Take both from its maker."
            )
    if v["drying"] == "yes":
        shank, head = shank * 2.0 / 3.0, head * 2.0 / 3.0
    short = 1.0
    if relative < full:
        short = relative / 4.0 - 2.0 if smooth else relative / 2.0 - 3.0
    pull = short * shank * diameter * length / 1000.0
    through = head * v["head_diameter"] ** 2 / 1000.0
    if smooth:
        through += shank * diameter * v["head_side_thickness"] / 1000.0
    capacity = min(pull, through)
    design = v["modification_factor"] * capacity / v["material_factor"]
    axial, lateral = v["axial_force"] / design, 0.0
    if v["lateral_force"] > 0.0:
        if v["lateral_capacity"] is None:
            raise missing(CALC_ID, "a shear force needs lateral_capacity.", "Take it from mechanical/J-7201.")
        lateral = v["lateral_force"] / v["lateral_capacity"]
    use = axial + lateral if smooth else axial**2 + lateral**2
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The nail is not strong enough.")
    return {
        "characteristic_capacity": capacity,
        "design_capacity": design,
        "withdrawal": pull,
        "head": through,
        "utilization": use,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Nails in withdrawal and combined load (Eurocode 5)",
        version="1.0.0",
        summary="Withdrawal and head pull-through capacity of a nail, and the check for pull and shear together.",
        keywords=(
            "nail",
            "withdrawal",
            "pull-through",
            "combined load",
            "ring shank nail",
            "抗拔",
            "钉头拉穿",
            "共同作用",
            "Eurocode 5",
            "EN 1995-1-1",
            "timber",
            "connection",
            "木结构",
            "连接",
        ),
        inputs=(
            Param(
                "nail", "smooth, or threaded: ring and annular nails.", kind="choice", choices=("smooth", "threaded")
            ),
            Param("diameter", "Diameter of the nail.", unit="mm", symbol="d", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "head_diameter", "Diameter of the head.", unit="mm", symbol="d_h", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "penetration",
                "Length in the member at the point, for threaded nails the length of the thread in it.",
                unit="mm",
                symbol="t_pen",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "head_side_thickness",
                "Thickness of the member at the head. Counts for smooth nails.",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            RHO_K,
            Param(
                "withdrawal_strength",
                "Characteristic withdrawal strength of the product. Needed for threaded nails.",
                unit="MPa",
                symbol="f_ax",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "head_strength",
                "Characteristic pull-through strength of the product. Needed for threaded nails.",
                unit="MPa",
                symbol="f_head",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "drying",
                "yes: the timber is put in place wet and dries under load.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="dry timber",
            ),
            K_MOD,
            GAMMA_JOINT,
            Param(
                "axial_force",
                "Design pull on one nail.",
                unit="kN",
                symbol="F_ax,E",
                required=False,
                default=0.0,
                default_reason="no pull",
                hard_min=0.0,
            ),
            Param(
                "lateral_force",
                "Design shear force on one fastener.",
                unit="kN",
                symbol="F_v,E",
                required=False,
                default=0.0,
                default_reason="no shear",
                hard_min=0.0,
            ),
            Param(
                "lateral_capacity",
                "Design shear capacity of one fastener, from mechanical/J-7201 or J-7202. Needed with a shear force.",
                unit="kN",
                symbol="F_v,d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("characteristic_capacity", "Characteristic capacity in pull.", "kN", "F_ax,k"),
            Output("design_capacity", "Design capacity in pull.", "kN", "F_ax,d"),
            Output("withdrawal", "Characteristic capacity for the shank.", "kN", "F_1"),
            Output("head", "Characteristic capacity for the head.", "kN", "F_2"),
            Output("utilization", "Utilization for pull and shear together.", "1", "U"),
        ),
        formulas=(
            "threaded: F_ax,k = min(f_ax·d·t_pen, f_head·d_h²)",
            "smooth: F_ax,k = min(f_ax·d·t_pen, f_ax·d·t + f_head·d_h²)",
            "smooth: f_ax = 20·10^-6·ρ_k², f_head = 70·10^-6·ρ_k²",
            "short: smooth below 12·d times t_pen/(4·d) - 2, threaded below 8·d times t_pen/(2·d) - 3",
            "smooth: F_ax,E/F_ax,d + F_v,E/F_v,d ≤ 1; threaded: the sum of the squares",
        ),
        assumptions=(
            "The nail stands at right angles to the grain, or slants with at least two nails in the joint.",
            "The reduction for a short nail applies to the shank only.",
        ),
        limitations=(
            EC5_SCOPE,
            "Smooth nails may not carry a permanent or long-term pull.",
            "Nails in end grain carry no pull at all.",
            "Spacing and edges are the same as for shear: mechanical/J-7212.",
        ),
        sources=(en1995("8.3.2, 8.3.3", "Equations 8.23 to 8.28."),),
        related=(
            "mechanical/J-7203",
            "mechanical/J-7201",
            "mechanical/J-7208",
            "mechanical/J-7212",
        ),
        formula=_formula,
    )
)
