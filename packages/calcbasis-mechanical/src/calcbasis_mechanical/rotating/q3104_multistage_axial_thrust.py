"""mechanical/Q-3104 — axial thrust of a multistage pump on its bearing."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import PRESSURE_FORCE, circle

CALC_ID = "mechanical/Q-3104"


def _formula(v, ctx):
    hub = circle(v["hub_diameter"])
    ring = circle(v["seal_diameter"]) - hub
    if ring <= 0.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the wear ring must be larger than the hub.", hint="Check the diameters."
        )
    one = v["stage_pressure"] * ring  # kN for a share of one
    net, stages = v["stages"] - v["opposed_stages"], v["stages"] + v["opposed_stages"]
    outside = v["other_force"]
    thrust = net * v["side_share"] * one
    on_drum = v["drum_share"] * stages * v["stage_pressure"]
    drum = 0.0
    if v["drum_diameter"] is not None:
        if v["drum_diameter"] <= v["hub_diameter"]:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: the drum must be larger than the hub.", hint="Check drum_diameter."
            )
        drum = on_drum * (circle(v["drum_diameter"]) - hub)
    left = thrust + outside - drum
    out = {"stage_thrust": v["side_share"] * one, "impeller_thrust": thrust, "drum_force": drum, "bearing_load": left}
    loads = [left]
    if v["worn_side_share"] is not None:
        out["worn_bearing_load"] = net * v["worn_side_share"] * one + outside - drum
        loads.append(out["worn_bearing_load"])
    if thrust + outside > 0.0:
        out["balanced_diameter"] = 1000.0 * math.sqrt(4.0 / math.pi * (hub + (thrust + outside) / on_drum))
    if left < 0.0:
        ctx.warn("reversed", "The rotor is pushed away from the suction side: the bearing must hold both directions.")
    if v["bearing_capacity"] is not None:
        out["bearing_use"] = max(abs(x) for x in loads) / v["bearing_capacity"]
        if out["bearing_use"] > 1.0:
            ctx.warn("bearing_overload", "The thrust bearing is overloaded: enlarge the drum or the bearing.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Axial thrust of a multistage pump on its bearing",
        version="1.0.0",
        summary="Axial thrust of all impellers of a multistage pump, with stages in line or back to back and a balance drum, what is left for the thrust bearing new and with worn rings, and the drum diameter that would balance the pump.",
        keywords=(
            "multistage pump thrust",
            "thrust bearing load pump",
            "opposed impellers",
            "balance drum",
            "back to back stages",
            "多级泵轴向力",
            "推力轴承",
            "背靠背叶轮",
            "平衡鼓",
        ),
        inputs=(
            Param(
                "stages",
                "Number of stages that push towards the suction side.",
                symbol="z_1",
                hard_min=1.0,
                whole=True,
                hard_max=100.0,
            ),
            Param(
                "opposed_stages",
                "Number of stages turned the other way.",
                symbol="z_2",
                required=False,
                default=0,
                default_reason="all stages in line",
                hard_min=0.0,
                hard_max=100.0,
                whole=True,
            ),
            Param(
                "stage_pressure",
                "Pressure rise of one stage.",
                unit="kPa",
                symbol="Δp",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "seal_diameter",
                "Diameter of the wear ring at the impeller eye.",
                unit="mm",
                symbol="D_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "hub_diameter",
                "Diameter of the hub or the shaft sleeve behind the impeller.",
                unit="mm",
                symbol="d_h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "side_share",
                "Mean pressure difference on the ring between hub and wear ring, over the pressure rise of the stage.",
                symbol="k_s",
                required=False,
                default=1.0,
                default_reason="full pressure rise, on the safe side",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "worn_side_share",
                "The same share with worn rings.",
                symbol="k_w",
                required=False,
                hard_min=0.0,
                hard_max=1.5,
            ),
            Param(
                "drum_diameter",
                "Diameter of the balance drum.",
                unit="mm",
                symbol="D_b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "drum_share",
                "Pressure difference over the drum, over the pressure rise of the whole pump.",
                symbol="k_d",
                required=False,
                default=1.0,
                default_reason="free line back to the suction",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "other_force",
                "Other axial force towards the suction side, such as that of a coupling.",
                unit="kN",
                symbol="F_x",
                required=False,
                default=0.0,
                default_reason="none",
            ),
            Param(
                "bearing_capacity",
                "Load that the thrust bearing may carry.",
                unit="kN",
                symbol="F_z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("stage_thrust", "Thrust of one impeller.", "kN", "F_1"),
            Output("impeller_thrust", "Thrust of all impellers.", "kN", "F_i"),
            Output("drum_force", "Force of the drum away from the suction side.", "kN", "F_d"),
            Output("bearing_load", "Force left for the bearing, towards the suction side when positive.", "kN", "F_a"),
            Output("worn_bearing_load", "The same with worn rings.", "kN", "F_w"),
            Output("balanced_diameter", "Drum diameter that takes away the whole thrust.", "mm", "D_0"),
            Output("bearing_use", "Largest bearing load over what the bearing may carry.", "1", "y"),
        ),
        formulas=(
            "F_1 = k_s·Δp·π/4·(D_s² − d_h²), F_i = (z_1 − z_2)·F_1",
            "F_d = k_d·(z_1 + z_2)·Δp·π/4·(D_b² − d_h²)",
            "F_a = F_i + F_x − F_d",
        ),
        assumptions=(
            "All stages are equal.",
            "The stages turned the other way push with the same force in the opposite direction.",
            "The space behind the drum has suction pressure, apart from the share given.",
        ),
        limitations=(
            "The momentum of the inflow is left out; it lowers the thrust a little.",
            "At small flow and with worn rings the pressure beside the impellers changes, so test the bearing at both ends of the curve.",
            "Sleeves between groups of opposed stages can add forces of their own.",
        ),
        sources=(PRESSURE_FORCE,),
        related=(
            "mechanical/Q-3101",
            "mechanical/Q-3103",
            "mechanical/M-3312",
        ),
        formula=_formula,
    )
)
