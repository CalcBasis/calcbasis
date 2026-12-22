"""mechanical/M-6206 — stiffness of a carriage that is moved by a toothed belt."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import need, optional

CALC_ID = "mechanical/M-6206"
SPRINGS = Source(
    title="Carriage between two pretensioned belt spans",
    license_status="own_derivation",
    note="Both spans from the carriage to the driven pulley act as springs side by side, C/L_1 and C/L_2, as long as neither goes slack. The teeth in "
    "mesh give an extra spring in series. A force on the carriage is shared by the spans in proportion to their stiffness.",
)


def _formula(v, ctx):
    loop, near = v["belt_length"], v["near_span"]
    if near >= loop:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the span between carriage and pulley is longer than the whole belt.",
            hint="belt_length is the free length of the loop from the carriage around all pulleys back to it.",
        )
    far = loop - near
    ea = v["belt_stiffness"] * 1e3
    spans = ea * (1.0 / near + 1.0 / far)
    total = spans
    if v["tooth_stiffness"] is not None:
        need(CALC_ID, v, "the give of the teeth", "teeth_in_mesh")
        total = 1.0 / (1.0 / spans + 1.0 / (v["tooth_stiffness"] * v["teeth_in_mesh"]))
    softest = 4.0 * ea / loop
    out = {
        "stiffness": total,
        "span_stiffness": spans,
        "lowest_span_stiffness": softest,
        "natural_frequency": math.sqrt(total * 1e3 / v["carriage_mass"]) / (2.0 * math.pi),
    }
    force = v["external_force"] + v["carriage_mass"] * v["acceleration"]
    if force > 0.0:
        out["force"] = force
        out["deflection"] = force / total
        out["tight_rise"] = force * far / loop
        out["pretension_needed"] = force * near / loop + v["smallest_tension"]
        out["tight_tension"] = max(out["pretension_needed"], v["pretension"] or 0.0) + out["tight_rise"]
        if v["pretension"] is not None:
            if v["pretension"] < force * near / loop:
                ctx.warn(
                    "belt_slack",
                    "The slack span loses its tension. The belt can jump teeth, and the axis is much softer than calculated.",
                )
            out["shaft_load"] = 2.0 * v["pretension"] + force * (far - near) / loop
        if v["pulley_diameter"] is not None:
            out["torque"] = force * v["pulley_diameter"] / 2e3
    if v["pulley_diameter"] is not None:
        out["travel_per_turn"] = math.pi * v["pulley_diameter"]
    if v["controller_frequency"] is not None:
        out["frequency_ratio"] = out["natural_frequency"] / v["controller_frequency"]
        if out["frequency_ratio"] < 3.0:
            ctx.warn(
                "may_oscillate",
                "The natural frequency is less than three times the control bandwidth. The axis may oscillate.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Toothed belt axis: stiffness, position error and frequency",
        version="1.0.0",
        summary="Stiffness of a carriage on a toothed belt at its place along the travel, how far it gives under a force or an acceleration, its natural "
        "frequency, and the pretension that keeps the slack side tight.",
        keywords=(
            "timing belt linear axis",
            "belt drive positioning error",
            "belt stiffness",
            "gantry belt natural frequency",
            "timing belt pretension linear",
            "3D printer belt stiffness",
            "同步带直线模组",
            "皮带模组定位误差",
            "同步带刚度",
            "同步带伸长",
            "龙门轴固有频率",
            "同步带预紧",
        ),
        inputs=(
            positive(
                "belt_stiffness",
                "Stiffness of the belt: force per strain, for the width used, from the belt maker.",
                "kN",
                "C",
            ),
            positive("belt_length", "Length of the loop from the carriage around all pulleys back to it.", "mm", "L"),
            positive(
                "near_span", "Belt length from the carriage to the driven pulley on the pulling side.", "mm", "L_1"
            ),
            positive("carriage_mass", "Mass that moves with the carriage.", "kg", "m"),
            Param(
                "external_force",
                "Force on the carriage along the travel.",
                unit="N",
                symbol="F_x",
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "acceleration",
                "Acceleration of the carriage.",
                unit="m/s**2",
                symbol="a",
                default=0.0,
                default_reason="standstill",
                hard_min=0.0,
            ),
            optional("pretension", "Tension in the belt at rest.", "N", "F_V"),
            Param(
                "smallest_tension",
                "Tension that has to stay in the slack span.",
                unit="N",
                symbol="F_min",
                default=0.0,
                default_reason="just not slack",
                hard_min=0.0,
            ),
            optional("pulley_diameter", "Pitch diameter of the driven pulley.", "mm", "d"),
            optional("tooth_stiffness", "Stiffness of one tooth in mesh, for the width used.", "N/mm", "c_z"),
            optional("teeth_in_mesh", "Teeth in mesh with the driven pulley.", None, "z_e"),
            optional("controller_frequency", "Bandwidth of the position control.", "Hz", "f_R"),
        ),
        outputs=(
            Output("stiffness", "Stiffness at the carriage.", "N/mm", "k"),
            Output("deflection", "How far the carriage gives under the force.", "mm", "Δ x"),
            Output("natural_frequency", "Natural frequency of the carriage with the motor held.", "Hz", "f_0"),
            Output("pretension_needed", "Least tension at rest that keeps the slack span tight.", "N", "F_req"),
            Output("force", "Force that the belt transmits.", "N", "F"),
            Output("tight_rise", "Rise of the tension in the pulling span.", "N", "Δ F"),
            Output(
                "tight_tension",
                "Tension in the pulling span, with the needed or the given tension at rest.",
                "N",
                "F_1",
            ),
            Output("shaft_load", "Load on the shaft of the driven pulley with a turn of 180 degrees.", "N", "F_W"),
            Output("torque", "Torque at the driven pulley.", "N*m", "T"),
            Output("travel_per_turn", "Travel per turn of the pulley.", "mm", "s_u"),
            Output("span_stiffness", "Stiffness of both spans.", "N/mm", "k_s"),
            Output("lowest_span_stiffness", "Lowest stiffness of the spans along the loop.", "N/mm", "k_min"),
            Output("frequency_ratio", "Natural frequency over control bandwidth.", "1", "r"),
        ),
        formulas=(
            "k_s = C/L_1 + C/(L − L_1), k_min = 4·C/L",
            "1/k = 1/k_s + 1/(c_z·z_e)",
            "f_0 = √(k/m)/(2·π), r = f_0/f_R",
            "F = F_x + m·a, Δx = F/k, T = F·d/2, s_u = π·d",
            "ΔF = F·(L − L_1)/L, F_req = F·L_1/L + F_min",
            "F_1 = max(F_V, F_req) + ΔF, F_W = 2·F_V + F·(L − 2·L_1)/L",
        ),
        assumptions=(
            "The belt is linear and both spans stay tight.",
            "Idler pulleys turn easily and have no inertia.",
        ),
        limitations=(
            "Backlash in the teeth, the twist of the pulley shaft and pitch errors of the belt come on top.",
            "The strength of the teeth and the tension members is checked with the data of the belt maker.",
        ),
        sources=(SPRINGS,),
        related=("mechanical/M-6202", "mechanical/M-7304", "mechanical/M-7305"),
        formula=_formula,
    )
)
