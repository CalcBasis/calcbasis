"""mechanical/Q-3103 — balance drum of a multistage pump."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import DRUM, GAP_FLOW, circle, one_of
from .q3009_wear_ring_leakage import _formula as gap_flow

CALC_ID = "mechanical/Q-3103"


def _formula(v, ctx):
    given = one_of(CALC_ID, v, ("balanced_share", "drum_diameter"))
    thrust, drive, hub = v["thrust"], v["pressure_difference"], v["hub_diameter"]

    def diameter(force):
        return math.sqrt(hub**2 + 4.0e6 * force / (math.pi * drive))  # mm

    size = diameter(v["balanced_share"] * thrust) if given == "balanced_share" else v["drum_diameter"]
    if size <= hub:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the drum must be wider than the hub.", hint="Check the diameters."
        )
    force = drive * (circle(size) - circle(hub))
    gap = {n: v[n] for n in ("pressure_difference", "clearance", "length", "density", "viscosity", "roughness")}
    leak = gap_flow(
        gap
        | {"ring_diameter": size, "end_loss": 1.5, "rings": 1.0}
        | dict.fromkeys(("pump_flow", "pump_pressure", "worn_clearance")),
        ctx,
    )
    left = thrust - force
    out = {
        "drum_diameter_used": size,
        "drum_force": force,
        "residual_thrust": left,
        "leakage": leak["leakage"],
        "gap_velocity": leak["gap_velocity"],
        "leakage_power": leak["leakage"] / 3600.0 * drive,
    }
    if left < 0.0:
        ctx.warn(
            "reversed", "The drum takes more than the thrust, so the bearing is loaded away from the suction side."
        )
    if v["bearing_capacity"] is not None:
        capacity = v["bearing_capacity"]
        if capacity < thrust:
            out["least_drum_diameter"] = diameter(thrust - capacity)
        out["largest_drum_diameter"] = diameter(thrust + capacity)
        if abs(left) > capacity * (1.0 + 1e-12):
            ctx.warn("bearing_overloaded", "The thrust that is left exceeds the capacity of the bearing.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Balance drum of a multistage pump",
        version="1.0.0",
        summary="Diameter of the balance drum that takes up a share of the axial thrust of a multistage pump, the thrust left for the bearing, the leakage through its gap and the power that goes with it.",
        keywords=(
            "balance drum",
            "balancing piston",
            "residual axial thrust",
            "balance leak-off",
            "平衡鼓",
            "平衡活塞",
            "残余轴向力",
            "平衡水泄漏",
        ),
        inputs=(
            Param(
                "thrust",
                "Axial thrust of all impellers towards the suction side.",
                unit="kN",
                symbol="F_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pressure_difference",
                "Pressure before the drum less that behind it.",
                unit="kPa",
                symbol="Δp_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "hub_diameter", "Diameter of the hub or sleeve before the drum.", unit="mm", symbol="D_h", hard_min=0.0
            ),
            Param(
                "balanced_share",
                "Share of the thrust that the drum takes, when its diameter is wanted.",
                symbol="s_b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.5,
            ),
            Param(
                "drum_diameter",
                "Diameter of the drum, when it is given.",
                unit="mm",
                symbol="D_b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("clearance", "Gap on the radius.", unit="mm", symbol="s", hard_min=0.0, hard_min_exclusive=True),
            Param("length", "Length of the gap.", unit="mm", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "density", "Density of the liquid.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("viscosity", "Dynamic viscosity.", unit="mPa*s", symbol="μ", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "roughness",
                "Roughness of the walls of the gap.",
                unit="mm",
                symbol="ε",
                required=False,
                default=0.0,
                default_reason="smooth",
                hard_min=0.0,
            ),
            Param(
                "bearing_capacity",
                "Axial load that the thrust bearing may carry.",
                unit="kN",
                symbol="F_z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("drum_diameter_used", "Diameter of the drum.", "mm", "D_b"),
            Output("drum_force", "Force of the drum away from the suction side.", "kN", "F_b"),
            Output("residual_thrust", "Thrust left for the bearing, positive towards the suction side.", "kN", "F_r"),
            Output("leakage", "Flow through the gap.", "m**3/h", "Q_L"),
            Output("gap_velocity", "Velocity in the gap.", "m/s", "c"),
            Output("leakage_power", "Hydraulic power lost with the leakage.", "kW", "P_L"),
            Output("least_drum_diameter", "Least diameter that the bearing allows.", "mm", "D_1"),
            Output(
                "largest_drum_diameter", "Largest diameter that the bearing allows in the other direction.", "mm", "D_2"
            ),
        ),
        formulas=(
            "F_b = Δp_b·π/4·(D_b² − D_h²), F_r = F_a − F_b",
            "D_b = √[D_h² + 4·s_b·F_a/(π·Δp_b)]",
            "Δp_b = ρ/2·c²·[1.5 + f·L/(2·s)], Q_L = π·D_b·s·c",
            "P_L = Q_L·Δp_b",
        ),
        assumptions=(
            "The full pressure difference stands over the drum, and the space behind it is led back to the suction.",
            "The gap is even around the drum and the shaft does not swirl the liquid in it.",
        ),
        limitations=(
            "The thrust changes with wear and with the flow, while the drum force does not: check both ends of the range.",
            "The pressure behind the drum rises when the return pipe is too small.",
            "Balance discs set their own gap and are not covered.",
        ),
        sources=(
            DRUM,
            GAP_FLOW,
        ),
        related=(
            "mechanical/Q-3101",
            "mechanical/Q-3009",
        ),
        formula=_formula,
    )
)
