"""mechanical/M-8303 — cylindrical joint held by a retaining compound."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._press_fit import friction
from ._strength import need, optional

CALC_ID = "mechanical/M-8303"
SHEAR = Source(
    title="Adhesive film around a shaft in shear",
    license_status="own_derivation",
    note="An even shear stress on the area π·d·L gives an axial force τ·π·d·L and a torque τ·π·d²·L/2. Torque and axial force together add as vectors. "
    "In a press or shrink fit the friction μ·p of the fit works beside the adhesive.",
)


def _formula(v, ctx):
    d, length = v["diameter"], v["joint_length"]
    film = v["shear_strength"] * v["reduction"]
    fit = 0.0
    if v["fit_pressure"] is not None:
        need(CALC_ID, v, "the friction of the fit", "friction")
        fit = v["friction"] * v["fit_pressure"]
    total = film + fit
    out = {"working_strength": total}
    load = None
    if v["torque"] is not None or v["axial_force"] is not None:
        around = 2e3 * (v["torque"] or 0.0) / d
        load = math.hypot(around, (v["axial_force"] or 0.0) * 1e3)
        out["required_length"] = load * v["safety"] / (math.pi * d * total)
    if length is None:
        if load is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: neither a length nor a load is given.",
                hint="Give joint_length for the capacity, or torque or axial_force for the length.",
            )
        length = out["required_length"]
    area = math.pi * d * length
    out["joint_area"] = area
    out["axial_capacity"] = total * area / 1e3
    out["torque_capacity"] = total * area * d / 2e3
    if load is not None:
        out["shear_stress"] = load / area
        out["safety_factor"] = total * area / load
        if out["safety_factor"] < v["safety"] * (1.0 - 1e-9):
            ctx.warn("too_weak", "The joint does not reach the wanted safety. Make it longer or thicker.")
    if v["gap"] is not None:
        out["adhesive_volume"] = math.pi * d * length * v["gap"] / 2.0 / 1e3
        if v["largest_gap"] is not None and v["gap"] > v["largest_gap"]:
            ctx.warn("gap_too_large", "The gap is larger than the adhesive can fill at full strength.")
    if length > 1.5 * d:
        ctx.warn(
            "long_joint",
            "The joint is longer than one and a half diameters. The film is then loaded mostly at its ends.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Retaining compound joint: torque, axial force and length",
        version="1.0.0",
        summary="Torque and axial force that a shaft glued into a hub or a bearing glued into its seat can carry, with reduction factors and with an extra "
        "press fit, or the joint length for a load, and the volume of adhesive.",
        keywords=(
            "retaining compound",
            "anaerobic adhesive shaft",
            "bonded shaft hub joint",
            "glued bearing",
            "shaft collar adhesive",
            "slip fit adhesive torque",
            "固持胶",
            "圆柱形固持",
            "厌氧胶轴套",
            "胶接轴毂",
            "轴承胶粘固定",
            "套接胶接",
        ),
        inputs=(
            positive("diameter", "Diameter of the joint.", "mm", "d"),
            optional("joint_length", "Length of the joint. Left out: found from the load.", "mm", "L"),
            positive(
                "shear_strength",
                "Shear strength of the adhesive from its data sheet (pin and collar test).",
                "MPa",
                "τ_B",
            ),
            Param(
                "reduction",
                "Product of all reduction factors: material, gap, roughness, size, temperature, ageing, alternating load.",
                symbol="f",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.5,
            ),
            optional("torque", "Torque to transmit.", "N*m", "T"),
            optional("axial_force", "Axial force to transmit.", "kN", "F_a"),
            Param(
                "safety",
                "Wanted safety.",
                symbol="S_w",
                default=1.0,
                default_reason="the reduction factors hold the reserve",
                hard_min=1.0,
            ),
            optional("fit_pressure", "Pressure of a press or shrink fit; leave out for a slip fit.", "MPa", "p"),
            friction("friction", "Friction coefficient of this fit with cured adhesive.", "μ"),
            optional("gap", "Clearance on the diameter.", "mm", "c"),
            optional("largest_gap", "Largest clearance for the adhesive, from its data sheet.", "mm", "c_max"),
        ),
        outputs=(
            Output("torque_capacity", "Torque at which the joint breaks.", "N*m", "T_B"),
            Output("axial_capacity", "Axial force at which the joint breaks.", "kN", "F_B"),
            Output("safety_factor", "Strength over load.", "1", "S"),
            Output("required_length", "Joint length for the wanted safety.", "mm", "L_req"),
            Output("shear_stress", "Shear stress under the load.", "MPa", "τ"),
            Output("working_strength", "Shear strength that is used, with the friction of the fit.", "MPa", "τ_w"),
            Output("joint_area", "Area of the joint.", "mm**2", "A"),
            Output("adhesive_volume", "Adhesive that fills the gap.", "cm**3", "V"),
        ),
        formulas=(
            "τ_w = f·τ_B + μ·p, A = π·d·L",
            "F_B = τ_w·A, T_B = τ_w·A·d/2",
            "F_e = √[(2·T/d)² + F_a²], τ = F_e/A, S = τ_w/τ",
            "L_req = S_w·F_e/(π·d·τ_w), V = π·d·L·c/2",
        ),
        assumptions=(
            "The film fills the whole joint and carries evenly.",
            "In a press fit the adhesive keeps its strength and the pressure stays.",
        ),
        limitations=(
            "The strength of the data sheet holds for clean steel at room temperature. Stainless steel, aluminium, oil and heat lower it a lot.",
            "Bending of the shaft in the joint is not included.",
            "The joint can only be taken apart with heat; some bearings do not stand it.",
        ),
        sources=(SHEAR,),
        related=("mechanical/M-8301", "mechanical/M-2401", "mechanical/M-8302"),
        formula=_formula,
    )
)
