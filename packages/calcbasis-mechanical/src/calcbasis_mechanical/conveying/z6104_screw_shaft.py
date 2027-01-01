"""mechanical/Z-6104 — strength of a screw conveyor shaft: pipe, coupling shaft and bolts."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import SCREW_SHAFT, scope_error

CALC_ID = "mechanical/Z-6104"


def _formula(v, ctx):
    outer, inner, shaft = v["pipe_outer"], v["pipe_inner"], v["shaft_diameter"]
    count, bolt = v["bolts"], v["bolt_diameter"]
    if inner >= outer or shaft > inner * (1.0 + 1e-9):
        raise CalcError("invalid_value", f"{CALC_ID}: the shaft must fit into the pipe.", hint="Check the diameters.")
    if bolt >= shaft:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the bolts are not thinner than the shaft.", hint="Check bolt_diameter."
        )
    # stress per N·mm of torque
    unit = {
        "pipe": 16.0 * outer / (math.pi * (outer**4 - inner**4)),
        "shaft": 16.0 / (math.pi * shaft**3),
        "bolt": 4.0 / (math.pi * count * bolt**2 * shaft),
        "wall": 4.0 / (count * bolt * (outer**2 - inner**2)),
    }
    limit = {"pipe": v["pipe_shear"], "shaft": v["shaft_shear"], "bolt": v["bolt_shear"], "wall": v["pipe_pressure"]}
    torque = 1000.0 * v["torque"]
    takes = [limit[k] / unit[k] / 1000.0 for k in unit]
    least = min(takes)
    out = {
        "pipe_stress": torque * unit["pipe"],
        "shaft_stress": torque * unit["shaft"],
        "bolt_stress": torque * unit["bolt"],
        "wall_pressure": torque * unit["wall"],
        "shaft_pressure": 6.0 * torque / (count * bolt * shaft**2),
        "pipe_torque": takes[0],
        "shaft_torque": takes[1],
        "bolt_torque": takes[2],
        "wall_torque": takes[3],
        "torque_limit": least,
        "weakest_part": float(takes.index(least) + 1),
        "utilization": v["torque"] / least,
    }
    if out["utilization"] > 1.0 + 1e-9:
        ctx.warn("overloaded", "The torque is above what the weakest part can take.")
    thrust = [v[k] for k in ("effective_diameter", "pitch", "flight_friction")]
    if all(x is not None for x in thrust):
        size, pitch, rub = thrust
        push = math.atan(pitch / (math.pi * size)) + math.atan(rub)
        if push >= math.radians(89.9):
            raise scope_error(CALC_ID, "the flight is too steep and rough for a thrust.", "Check pitch and friction.")
        out["thrust"] = 2.0 * torque / (size * math.tan(push)) / 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Strength of a screw conveyor shaft: pipe, coupling shaft and bolts",
        version="1.0.0",
        summary="Shear stress in the pipe and coupling shaft of a screw conveyor, shear and bearing pressure of its coupling bolts, the torque that each part can take, the weakest one, and the axial thrust.",
        keywords=(
            "screw conveyor shaft",
            "coupling bolts",
            "torque rating",
            "pipe torsion",
            "axial thrust",
            "螺旋轴",
            "联轴节",
            "传扭能力",
            "轴向推力",
        ),
        inputs=(
            Param("torque", "Torque in the screw.", unit="N*m", symbol="T", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "pipe_outer",
                "Outer diameter of the pipe.",
                unit="mm",
                symbol="D_o",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pipe_inner",
                "Inner diameter of the pipe or its bushing where the shaft sits.",
                unit="mm",
                symbol="D_i",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shaft_diameter",
                "Diameter of the coupling shaft.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bolts",
                "Number of bolts through one end of the shaft.",
                symbol="z",
                hard_min=1.0,
                whole=True,
                hard_max=6.0,
            ),
            Param(
                "bolt_diameter",
                "Diameter of the bolts in the shear planes.",
                unit="mm",
                symbol="d_b",
                hard_min=0.0,
                hard_min_exclusive=True,
                metric_thread=True,
            ),
            Param(
                "pipe_shear",
                "Allowed shear stress of the pipe.",
                unit="MPa",
                symbol="τ_R",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shaft_shear",
                "Allowed shear stress of the shaft at its bolt holes, on the full section.",
                unit="MPa",
                symbol="τ_W",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bolt_shear",
                "Allowed shear stress of the bolts.",
                unit="MPa",
                symbol="τ_B",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pipe_pressure",
                "Allowed bearing pressure in the pipe wall.",
                unit="MPa",
                symbol="p_R",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "effective_diameter",
                "Diameter at which the material acts on the flights.",
                unit="mm",
                symbol="d_e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pitch",
                "Pitch of the screw.",
                unit="mm",
                symbol="S",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flight_friction",
                "Friction of the material on the flights.",
                symbol="μ_s",
                required=False,
                hard_min=0.0,
                hard_max=2.0,
            ),
        ),
        outputs=(
            Output("pipe_stress", "Shear stress in the pipe.", "MPa", "τ_1"),
            Output("shaft_stress", "Shear stress in the shaft.", "MPa", "τ_2"),
            Output("bolt_stress", "Shear stress in the bolts.", "MPa", "τ_3"),
            Output("wall_pressure", "Bearing pressure in the pipe wall.", "MPa", "p_4"),
            Output("shaft_pressure", "Greatest bearing pressure in the shaft, for information.", "MPa", "p_5"),
            Output("pipe_torque", "Torque that the pipe takes.", "N*m", "T_1"),
            Output("shaft_torque", "Torque that the shaft takes.", "N*m", "T_2"),
            Output("bolt_torque", "Torque that the bolts take in shear.", "N*m", "T_3"),
            Output("wall_torque", "Torque that the pipe wall takes at the bolts.", "N*m", "T_4"),
            Output("torque_limit", "Least of these.", "N*m", "T_max"),
            Output("weakest_part", "1 pipe, 2 shaft, 3 bolts in shear, 4 pipe wall at the bolts.", "1", "k"),
            Output("utilization", "Torque over the limit.", "1", "u"),
            Output("thrust", "Axial thrust from this torque.", "kN", "F_a"),
        ),
        formulas=(
            "τ_1 = 16000·T·D_o/(π·(D_o⁴ − D_i⁴)), τ_2 = 16000·T/(π·d³)",
            "τ_3 = 4000·T/(π·z·d_b²·d)",
            "p_4 = 4000·T/(z·d_b·(D_o² − D_i²)), p_5 = 6000·T/(z·d_b·d²)",
            "F_a = 2·T/(d_e·tan(α + ρ)), tan α = S/(π·d_e), tan ρ = μ_s",
        ),
        assumptions=(
            "All bolts share the torque equally and fit tightly.",
            "The whole torque of the screw passes through the coupling next to the drive.",
            "The thrust counts all torque as work on the material, which gives an upper value.",
        ),
        limitations=(
            "Bending of the shaft at hanger bearings and fatigue at the bolt holes are not covered.",
            "A jam can load the screw with the full stall torque of the motor: check with this torque too.",
        ),
        sources=(SCREW_SHAFT,),
        related=(
            "mechanical/Z-6101",
            "mechanical/Z-6105",
            "mechanical/Z-6001",
            "mechanical/M-2005",
            "mechanical/M-2503",
        ),
        formula=_formula,
    )
)
