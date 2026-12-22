"""mechanical/M-4604 — deflection of a worm shaft between its bearings."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._vibration import ELASTIC_MODULUS

CALC_ID = "mechanical/M-4604"

BEAM = Source(
    title="Beam on two supports with a force and a moment at one point",
    license_status="own_derivation",
    note="Force F at the distances l_a and l_b from the bearings: deflection F·l_a²·l_b²/(3·E·I·l). A moment M at the same "
    "point: M·l_a·l_b·(l_b − l_a)/(3·E·I·l), which is zero in the middle. The axial force of the worm acts on the "
    "reference circle and so bends the shaft in the plane of the radial force.",
)


def _formula(v, ctx):
    span = v["bearing_span"]
    left = span / 2.0 if v["mesh_position"] is None else v["mesh_position"]
    if left >= span:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the mesh at {left:g} mm is not between the bearings ({span:g} mm apart).",
            hint="Measure mesh_position from the left bearing.",
        )
    right = span - left
    d = v["core_diameter"]
    stiff = v["elastic_modulus"] * math.pi * d**4 / 64.0
    moment = v["axial_force"] * v["worm_diameter"] / 2.0 if v["worm_diameter"] is not None else 0.0
    if v["axial_force"] and v["worm_diameter"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the axial force bends the shaft by its lever arm, the reference radius of the worm.",
            hint="Give worm_diameter, or leave axial_force out.",
        )
    pull = left**2 * right**2 / (3.0 * stiff * span)
    around = v["tangential_force"] * pull
    # worst direction of the axial force: the moment adds to the radial force
    spread = v["radial_force"] * pull + abs(moment * left * right * (right - left) / (3.0 * stiff * span))
    bend_around = v["tangential_force"] * left * right / span
    bend_spread = v["radial_force"] * left * right / span + moment * max(left, right) / span
    bending = math.hypot(bend_around, bend_spread)
    total = math.hypot(around, spread)
    result = {
        "deflection": total,
        "deflection_radial": spread,
        "deflection_tangential": around,
        "bending_moment": bending / 1000.0,
        "bending_stress": 32.0 * bending / (math.pi * d**3),
        "stiffness": 1.0 / pull / 1000.0,
    }
    limit = v["allowable_deflection"]
    if limit is not None:
        result["utilization"] = 100.0 * total / limit
        result["required_core_diameter"] = d * (total / limit) ** 0.25
        if total > limit * (1.0 + 1e-9):
            ctx.warn(
                "deflection_too_large",
                f"The worm bends by {total:.3g} mm, more than the {limit:g} mm allowed. Use a thicker worm or a shorter span.",
            )
    return result


def _force(name: str, text: str, symbol: str, **more) -> Param:
    return Param(name, text, unit="N", symbol=symbol, hard_min=0.0, **more)


register(
    Calculation(
        id=CALC_ID,
        name="Worm shaft deflection",
        version="1.0.0",
        summary=(
            "Deflection, bending moment and bending stress of a worm shaft between two bearings under the tangential, radial and axial "
            "force of the mesh, compared with an allowable deflection."
        ),
        keywords=(
            "worm shaft deflection",
            "worm bending",
            "worm stiffness",
            "bearing span of a worm",
            "worm shaft stress",
            "蜗杆轴挠度",
            "蜗杆刚度",
            "蜗杆弯曲",
            "蜗杆轴支承跨距",
        ),
        inputs=(
            _force("tangential_force", "Tangential force on the worm, from mechanical/M-4602.", "F_t1"),
            _force("radial_force", "Radial force.", "F_r"),
            _force(
                "axial_force",
                "Axial force on the worm. It only bends the shaft; its push along the shaft is not counted.",
                "F_x1",
                default=0.0,
                default_reason="its bending left out",
            ),
            positive(
                "worm_diameter", "Reference diameter of the worm, for the axial force.", "mm", "d_1", required=False
            ),
            positive(
                "core_diameter",
                "Diameter of a smooth shaft with the same stiffness. The root diameter of the worm is on the safe side.",
                "mm",
                "d_f1",
            ),
            positive("bearing_span", "Distance of the bearings.", "mm", "l"),
            positive(
                "mesh_position",
                "Distance of the mesh from the left bearing. Leave out for the middle.",
                "mm",
                "l_a",
                required=False,
            ),
            ELASTIC_MODULUS,
            positive(
                "allowable_deflection",
                "Largest deflection wanted at the mesh; the maker or the design code sets it, often as a part of the module.",
                "mm",
                "f_max",
                required=False,
            ),
        ),
        outputs=(
            Output("deflection", "Deflection at the mesh.", "mm", "f"),
            Output("deflection_radial", "Part away from the wheel.", "mm", "f_r"),
            Output("deflection_tangential", "Part across, along the wheel axis.", "mm", "f_t"),
            Output("utilization", "Deflection over the allowable one.", "percent", "U"),
            Output("required_core_diameter", "Core diameter that just keeps the allowable deflection.", "mm", "d_req"),
            Output("bending_moment", "Largest bending moment.", "N*m", "M_b"),
            Output("bending_stress", "Nominal bending stress in the core.", "MPa", "σ_b"),
            Output("stiffness", "Force at the mesh per deflection.", "kN/mm", "c"),
        ),
        formulas=(
            "I = π·d_f1⁴/64, l_b = l − l_a",
            "f_t = F_t1·l_a²·l_b²/(3·E·I·l)",
            "f_r = F_r·l_a²·l_b²/(3·E·I·l) + F_x1·d_1/2·l_a·l_b·|l_b − l_a|/(3·E·I·l)",
            "f = √(f_t² + f_r²)",
            "M_b = √((F_t1·l_a·l_b/l)² + (F_r·l_a·l_b/l + F_x1·d_1/2·max(l_a, l_b)/l)²)",
            "σ_b = 32·M_b/(π·d_f1³)",
        ),
        assumptions=(
            "Constant diameter between two bearings that do not take moments.",
            "The axial force acts in its worst direction, so its moment adds to the radial force.",
        ),
        limitations=(
            "For a stepped shaft use mechanical/M-2101.",
            "Bearing and housing deflection come on top; notch effect and torque are not in the stress.",
        ),
        sources=(BEAM,),
        related=("mechanical/M-4602", "mechanical/M-2101", "mechanical/M-2006"),
        formula=_formula,
    )
)
