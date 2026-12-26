"""mechanical/Y-2401 — broaching: force, teeth in the cut, power and strength of the broach."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import ISCAR, KC1, MC, POWER, SHAPE, WEAR, many, need, specific_force

CALC_ID = "mechanical/Y-2401"


def _formula(v, ctx):
    rise = v["rise_per_tooth"]
    engaged = many(CALC_ID, v["cut_length"] / v["tooth_pitch"], "teeth")
    kc = specific_force(v["unit_cutting_force"], v["thickness_exponent"], rise, 0.0, v["force_factor"])
    if engaged == 1:
        ctx.warn("single_tooth", "Only one tooth cuts at a time: the broach is badly guided. Use a smaller pitch.")
    out = {}
    if v["stock"] is not None:
        cutting = many(CALC_ID, v["stock"] / rise, "teeth")
        out["cutting_teeth"] = cutting
        out["toothed_length"] = (cutting + v["finishing_teeth"]) * v["tooth_pitch"]
        out["time"] = (out["toothed_length"] + v["cut_length"]) / (1000.0 * v["cutting_speed"])
        engaged = min(engaged, cutting)
    force = engaged * v["edge_width"] * rise * kc
    if v["smallest_section"] is not None:
        out["stress"] = force / v["smallest_section"]
        if v["allowed_stress"] is not None:
            out["stress_use"] = out["stress"] / v["allowed_stress"]
            if out["stress_use"] > 1.0:
                ctx.warn(
                    "broach_overloaded", "The broach is overstressed: lower the rise per tooth or widen the pitch."
                )
    elif v["allowed_stress"] is not None:
        need(CALC_ID, v, ("smallest_section",), "the stress")
    if v["machine_force"] is not None:
        out["machine_use"] = force / v["machine_force"]
        if out["machine_use"] > 1.0:
            ctx.warn("machine_too_weak", "The machine cannot pull this broach.")
    return {
        "teeth_in_cut": engaged,
        "specific_force": kc,
        "force": force,
        "power": force * v["cutting_speed"] / 60000.0,
        **out,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Broaching: force, teeth in the cut, power and strength of the broach",
        version="1.0.0",
        summary="Largest pulling force of a broach from the rise per tooth, the width of the edge and the teeth in the cut, with power, cutting time and the stress in the smallest section.",
        keywords=(
            "broaching force",
            "rise per tooth",
            "pull broach",
            "broach strength",
            "拉削力",
            "齿升量",
            "拉刀",
            "拉床吨位",
        ),
        inputs=(
            Param(
                "rise_per_tooth",
                "Rise per tooth: chip thickness, on the radius for a round hole.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "edge_width",
                "Total width of the edge of one tooth: circumference for a round hole, slot width times number of slots for splines.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cut_length",
                "Length of the surface broached in one stroke.",
                unit="mm",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tooth_pitch",
                "Distance between two teeth.",
                unit="mm",
                symbol="p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            KC1,
            MC,
            WEAR,
            Param("cutting_speed", "Cutting speed.", unit="m/min", symbol="v_c", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "stock",
                "Total depth to remove, on the radius for a round hole.",
                unit="mm",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "finishing_teeth",
                "Teeth without rise at the end, for finishing and sizing.",
                symbol="z_f",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
                hard_max=1000.0,
                whole=True,
            ),
            Param(
                "smallest_section",
                "Smallest cross-section of the broach, at the first gullet or the pull end.",
                unit="mm**2",
                symbol="A",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowed_stress",
                "Tensile stress allowed in the broach.",
                unit="MPa",
                symbol="σ_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "machine_force",
                "Pulling force of the machine.",
                unit="N",
                symbol="F_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("teeth_in_cut", "Largest number of teeth in the cut at the same time.", "1", "z_e"),
            Output("specific_force", "Specific cutting force at this rise per tooth.", "MPa", "k_c"),
            Output("force", "Largest pulling force.", "N", "F"),
            Output("power", "Power at the largest force.", "kW", "P"),
            Output("cutting_teeth", "Number of teeth that take a chip.", "1", "z_c"),
            Output("toothed_length", "Length of all teeth.", "mm", "L_z"),
            Output("time", "Time of the cutting stroke.", "min", "t"),
            Output("stress", "Tensile stress in the smallest section.", "MPa", "σ"),
            Output("stress_use", "Stress over the stress allowed.", "1", "u_σ"),
            Output("machine_use", "Force over that of the machine.", "1", "u_m"),
        ),
        formulas=(
            "z_e = ⌈l/p⌉",
            "k_c = K·k_c1·h^(−m_c)",
            "F = z_e·b·h·k_c, P = F·v_c/60000",
            "z_c = ⌈s/h⌉, L_z = (z_c + z_f)·p, t = (L_z + l)/(1000·v_c)",
            "σ = F/A",
        ),
        assumptions=(
            "All teeth in the cut take the same rise and the same width.",
            "The finishing teeth add no force.",
        ),
        limitations=(
            "Friction in the bore and jammed chips are not included; the gullets must hold the whole chip of the cut length.",
            "The usual tables of the specific cutting force start near 0.05 to 0.1 mm. For the smaller rise of a broach the power law is stretched, so test values are better.",
            "Buckling of push broaches is not checked.",
        ),
        sources=(
            SHAPE,
            ISCAR,
            POWER,
        ),
        related=(
            "mechanical/Y-1201",
            "mechanical/Y-1205",
            "mechanical/Y-2405",
        ),
        formula=_formula,
    )
)
