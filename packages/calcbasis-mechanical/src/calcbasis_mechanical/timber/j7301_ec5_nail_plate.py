"""mechanical/J-7301 — punched metal plate in a truss joint (Eurocode 5)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_SCOPE, en1995, missing

CALC_ID = "mechanical/J-7301"


_STEEL = ("line_angle", "tension_0", "compression_0", "shear_0", "tension_90", "compression_90", "shear_90")


def _teeth(v) -> float:
    """Characteristic anchorage strength at the angles of the force, equations 8.42 to 8.44."""
    zero, square, beta = v["anchorage_0"], v["anchorage_90"], v["grain_angle"]
    alpha = min(abs(v["force_angle"]), 180.0 - abs(v["force_angle"]))
    curved = zero - (zero - square) * math.sin(math.radians(max(alpha, beta)))
    if beta > 45.0:
        return curved
    limit = v["limit_angle"]
    line = zero + v["slope_1"] * min(alpha, limit) + v["slope_2"] * max(alpha - limit, 0.0)
    return max(line - (line - square) * beta / 45.0, curved)


def _steel(v, along: float, across: float) -> tuple[float, float, float]:
    """Sum of 8.55 and the two characteristic capacities in N for forces in N."""
    length, turn = v["line_length"], math.radians(v["line_angle"])
    double = math.sin(2.0 * turn)
    normal = v["tension_0"] if along > 0.0 else v["compression_0"]
    level = max(
        abs(normal * length * math.sin(turn - math.radians(v["shear_angle"]) * double)),
        v["shear_0"] * length * math.cos(turn),
    )
    normal = v["tension_90"] if across > 0.0 else v["compression_90"]
    grip = 1.0 + v["shear_constant"] * double if along > 0.0 else 1.0
    upright = max(normal * length * math.cos(turn), grip * v["shear_90"] * length * math.sin(turn))
    factor = v["material_factor"]
    return (factor * along / level) ** 2 + (factor * across / upright) ** 2, level / factor, upright / factor


def _formula(v, ctx):
    force, moment = 1000.0 * v["force"], 1e6 * v["moment"]
    area, height, factor = v["effective_area"], v["effective_height"], v["modification_factor"] / v["material_factor"]
    strength = _teeth(v)
    pull = force / area
    twist = 4.0 * moment / (area * math.hypot(area / height, height))
    teeth = (pull / (factor * strength)) ** 2 + (twist / (factor * v["anchorage_0"])) ** 2
    steel, level, upright, best_x, best_y = 0.0, 0.0, 0.0, 0.0, 0.0
    given = [v[key] is not None for key in _STEEL]
    if v["line_length"] is not None:
        if not all(given):
            raise missing(
                CALC_ID, "the check of the steel needs all values of the plate.", "Give " + ", ".join(_STEEL) + "."
            )
        turn, angle = math.radians(v["line_angle"]), math.radians(v["force_angle"])
        couple = 4.0 * moment / v["line_length"]
        for sign in (1.0, -1.0):
            for other in (1.0, -1.0):
                along = force * math.cos(angle) + sign * couple * math.sin(turn)
                across = force * math.sin(angle) + other * couple * math.cos(turn)
                use, x, y = _steel(v, along, across)
                if use >= steel:
                    steel, level, upright, best_x, best_y = use, x, y, along, across
    elif any(given):
        raise missing(CALC_ID, "values of the steel without line_length.", "Give the length of the joint line.")
    if max(teeth, steel) > 1.0 + 1e-9:
        ctx.warn("overloaded", "The teeth or the steel of the plate are not strong enough. Use a larger plate.")
    return {
        "anchorage_strength": strength,
        "force_stress": pull,
        "moment_stress": twist,
        "anchorage_use": teeth,
        "plate_force_x": best_x / 1000.0,
        "plate_force_y": best_y / 1000.0,
        "plate_capacity_x": level / 1000.0,
        "plate_capacity_y": upright / 1000.0,
        "plate_use": steel,
        "utilization": max(teeth, steel),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Punched metal plate in a truss joint (Eurocode 5)",
        version="1.0.0",
        summary="Checks the teeth of a punched metal plate under force and moment and the steel of the plate along the joint line, from the values of the plate maker.",
        keywords=(
            "punched metal plate",
            "nail plate",
            "truss plate",
            "anchorage strength",
            "plate capacity",
            "齿板",
            "锚固",
            "桁架节点",
            "Eurocode 5",
            "EN 1995-1-1",
            "timber",
            "木结构",
        ),
        inputs=(
            Param(
                "force",
                "Design force on one plate, half of the force in the member.",
                unit="kN",
                symbol="F_Ed",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "moment",
                "Design moment on one plate.",
                unit="kN*m",
                symbol="M_Ed",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "force_angle",
                "Angle from the main direction of the plate to the force on the member beyond the joint line: 0 pulls along the plate, 180 pushes.",
                unit="deg",
                symbol="α",
                hard_min=-180.0,
                hard_max=180.0,
            ),
            Param(
                "grain_angle",
                "Angle between the force and the grain.",
                unit="deg",
                symbol="β",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "effective_area",
                "Area of the plate on the member without the strips along the edges and the joint line.",
                unit="mm**2",
                symbol="A_ef",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "effective_height",
                "Largest height of that area square to its longest side.",
                unit="mm",
                symbol="h_ef",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "anchorage_0",
                "Characteristic anchorage strength for α = β = 0.",
                unit="MPa",
                symbol="f_a,0,0,k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "anchorage_90",
                "Characteristic anchorage strength for α = β = 90°.",
                unit="MPa",
                symbol="f_a,90,90,k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("slope_1", "Constant k_1 of the plate in MPa per degree, mostly below 0.", unit="MPa", symbol="k_1"),
            Param("slope_2", "Constant k_2 of the plate in MPa per degree.", unit="MPa", symbol="k_2"),
            Param(
                "limit_angle",
                "Constant α_0 of the plate.",
                unit="deg",
                symbol="α_0",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=90.0,
            ),
            Param(
                "modification_factor",
                "Factor for load duration and moisture from mechanical/J-5101, for the teeth.",
                symbol="k_mod",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.1,
            ),
            Param(
                "material_factor",
                "Partial factor of the plate and its teeth.",
                symbol="γ_M",
                hard_min=1.0,
                required=False,
                default=1.25,
                default_reason="recommended",
            ),
            Param(
                "line_length",
                "Length of the joint line under the plate. Brings the check of the steel with the values below.",
                unit="mm",
                symbol="l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "line_angle",
                "Angle between the main direction of the plate and the joint line.",
                unit="deg",
                symbol="γ",
                required=False,
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "tension_0",
                "Tension capacity of the plate along its main direction.",
                unit="N/mm",
                symbol="f_t,0,k",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "compression_0",
                "Compression capacity along the main direction.",
                unit="N/mm",
                symbol="f_c,0,k",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_0",
                "Shear capacity along the main direction.",
                unit="N/mm",
                symbol="f_v,0,k",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tension_90",
                "Tension capacity across the main direction.",
                unit="N/mm",
                symbol="f_t,90,k",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "compression_90",
                "Compression capacity across the main direction.",
                unit="N/mm",
                symbol="f_c,90,k",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_90",
                "Shear capacity across the main direction.",
                unit="N/mm",
                symbol="f_v,90,k",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_angle",
                "Constant γ_0 of the plate.",
                unit="deg",
                symbol="γ_0",
                required=False,
                default=0.0,
                default_reason="none given",
                hard_min=0.0,
            ),
            Param(
                "shear_constant",
                "Constant k_v of the plate.",
                symbol="k_v",
                required=False,
                default=0.0,
                default_reason="none given",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("anchorage_strength", "Characteristic anchorage strength at the two angles.", "MPa", "f_a,α,β,k"),
            Output("force_stress", "Stress on the teeth from the force.", "MPa", "τ_F"),
            Output("moment_stress", "Stress on the teeth from the moment.", "MPa", "τ_M"),
            Output("anchorage_use", "Sum for the teeth, at most 1.", "1", "U_a"),
            Output("plate_force_x", "Largest force along the main direction.", "kN", "F_x"),
            Output("plate_force_y", "Largest force across it.", "kN", "F_y"),
            Output("plate_capacity_x", "Design capacity along the main direction.", "kN", "F_x,Rd"),
            Output("plate_capacity_y", "Design capacity across it.", "kN", "F_y,Rd"),
            Output("plate_use", "Sum for the steel, at most 1. 0 without the joint line.", "1", "U_p"),
            Output("utilization", "Larger of the two sums.", "1", "U"),
        ),
        formulas=(
            "(τ_F/f_a,α,β,d)² + (τ_M/f_a,0,0,d)² ≤ 1",
            "τ_F = F_Ed/A_ef, τ_M = 4·M_Ed/(A_ef·d_ef), d_ef = √((A_ef/h_ef)² + h_ef²)",
            "f_a,α,0,k = f_a,0,0,k + k_1·min(α, α_0) + k_2·max(α - α_0, 0)",
            "f_s = f_a,0,0,k - (f_a,0,0,k - f_a,90,90,k)·sin(max(α, β))",
            "f_a,α,β,k = f_s, for β ≤ 45° at least f_a,α,0,k - (f_a,α,0,k - f_a,90,90,k)·β/45°",
            "(F_x/F_x,Rd)² + (F_y/F_y,Rd)² ≤ 1",
            "F_x = F_Ed·cos α ± 4·M_Ed·sin γ/l, F_y = F_Ed·sin α ± 4·M_Ed·cos γ/l",
            "F_x,Rk = max(|f_n,0,k·l·sin(γ - γ_0·sin 2γ)|, |f_v,0,k·l·cos γ|)",
            "F_y,Rk = max(|f_n,90,k·l·cos γ|, k·f_v,90,k·l·sin γ)",
            "k = 1 + k_v·sin 2γ for F_x > 0, else 1",
        ),
        assumptions=(
            "One plate on each face of the joint, both alike.",
            "The signs of the parts from the moment are taken in the worst way.",
        ),
        limitations=(
            EC5_SCOPE,
            "The strengths and constants come from tests of the plate to EN 1075 and EN 14545: take them from the declaration of the maker.",
            "Contact between the members, which lowers the force on the teeth in compression, is left out.",
            "Members under a plate also need a check of splitting across the grain (mechanical/J-7210), and the plates must overlap each member enough for transport.",
            "A plate over more than two joint lines needs a check of each line.",
        ),
        sources=(en1995("8.8.4, 8.8.5.1, 8.8.5.2, Table 2.3", "Equations 8.42 to 8.49 and 8.52 to 8.60."),),
        related=(
            "mechanical/J-7101",
            "mechanical/J-7102",
            "mechanical/J-7103",
            "mechanical/J-8113",
        ),
        formula=_formula,
    )
)
