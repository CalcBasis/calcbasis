"""mechanical/Y-2103 — milling: power, torque and cutting force."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import ISCAR, KC1, MC, POWER, RAKE, SANDVIK, WEAR, edge_angle, milling_arc, specific_force, spindle_speed

CALC_ID = "mechanical/Y-2103"


def _formula(v, ctx):
    arc, top = milling_arc(CALC_ID, v)
    kappa = math.sin(math.radians(v["edge_angle"]))
    n = spindle_speed(v["cutting_speed"], v["diameter"])
    feed = v["feed_per_tooth"] * v["teeth"] * n
    rate = v["depth_of_cut"] * v["width_of_cut"] * feed / 1000.0
    mean = v["feed_per_tooth"] * kappa * 2.0 * v["width_of_cut"] / (v["diameter"] * arc)
    material = (v["unit_cutting_force"], v["thickness_exponent"])
    kc = specific_force(*material, mean, v["rake_angle"], v["force_factor"])
    power = rate * kc / 60000.0
    torque = 30000.0 * power / (math.pi * n)
    largest = v["feed_per_tooth"] * kappa * top
    peak = specific_force(*material, largest, v["rake_angle"], v["force_factor"]) * v["depth_of_cut"] * largest / kappa
    if v["teeth"] * arc < 2.0 * math.pi:
        ctx.warn(
            "cut_interrupted",
            "On average less than one tooth is in the cut: the torque swings between zero and its peak.",
        )
    out = {
        "spindle_speed": n,
        "feed_rate": feed,
        "removal_rate": rate,
        "mean_thickness": mean,
        "specific_force": kc,
        "power": power,
        "torque": torque,
        "mean_force": 2000.0 * torque / v["diameter"],
        "peak_tooth_force": peak,
    }
    if v["efficiency"] is not None:
        out["motor_power"] = power / v["efficiency"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Milling: power, torque and cutting force",
        version="1.0.0",
        summary="Cutting power, spindle torque, mean and peak tangential force of a milling cutter from the specific cutting force of the material at the mean chip thickness, with removal rate and motor power.",
        keywords=(
            "milling power",
            "milling torque",
            "milling force",
            "face milling power",
            "spindle torque milling",
            "铣削功率",
            "铣削扭矩",
            "铣削力",
            "面铣功率",
        ),
        inputs=(
            KC1,
            MC,
            Param(
                "diameter",
                "Diameter of the cutter at the depth of cut.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("teeth", "Number of teeth.", symbol="z", hard_min=1.0, whole=True, hard_max=1000.0),
            Param(
                "depth_of_cut", "Axial depth of cut.", unit="mm", symbol="a_p", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "width_of_cut",
                "Radial width of cut, at most the diameter.",
                unit="mm",
                symbol="a_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "position",
                "side: the cut starts or ends at the side of the cutter (up or down milling). centred: the cutter stands over the middle of the cut.",
                kind="choice",
                choices=("side", "centred"),
            ),
            edge_angle(required=False, default=90.0, default_reason="square shoulder cutter"),
            Param("feed_per_tooth", "Feed per tooth.", unit="mm", symbol="f_z", hard_min=0.0, hard_min_exclusive=True),
            Param("cutting_speed", "Cutting speed.", unit="m/min", symbol="v_c", hard_min=0.0, hard_min_exclusive=True),
            RAKE,
            WEAR,
            Param(
                "efficiency",
                "Efficiency from motor to spindle, for the motor power.",
                symbol="η",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("spindle_speed", "Spindle speed.", "rpm", "n"),
            Output("feed_rate", "Feed rate.", "mm/min", "v_f"),
            Output("removal_rate", "Material removal rate.", "cm**3/min", "Q"),
            Output("mean_thickness", "Mean chip thickness.", "mm", "h_m"),
            Output("specific_force", "Specific cutting force at the mean thickness.", "MPa", "k_c"),
            Output("power", "Cutting power.", "kW", "P_c"),
            Output("torque", "Mean torque.", "N*m", "M_c"),
            Output("mean_force", "Mean tangential force of all teeth together.", "N", "F_m"),
            Output("peak_tooth_force", "Largest tangential force on one tooth.", "N", "F_z"),
            Output("motor_power", "Power that the motor must give.", "kW", "P_m"),
        ),
        formulas=(
            "n = 1000·v_c/(π·D), v_f = f_z·z·n, Q = a_p·a_e·v_f/1000",
            "h_m = f_z·sin κ·2·a_e/(D·φ_s), φ_s in radians",
            "k_c = k_c1·h_m^(−m_c)·(1 − γ/100)·K",
            "P_c = Q·k_c/60000, M_c = 30000·P_c/(π·n), F_m = 2000·M_c/D",
            "F_z = k_c1·h_max^(1 − m_c)·(1 − γ/100)·K·a_p/sin κ",
            "P_m = P_c/η",
        ),
        assumptions=(
            "The specific cutting force at the mean chip thickness holds for the whole arc. The exact integral over the arc is lower by a few percent at most.",
            "The peak on one tooth is for an edge parallel to the axis; a helix spreads it.",
        ),
        limitations=(
            "Run-out loads single teeth more.",
            "The torque available at this spindle speed must be checked with mechanical/Y-1005.",
        ),
        sources=(
            SANDVIK,
            ISCAR,
            POWER,
        ),
        related=(
            "mechanical/Y-1005",
            "mechanical/Y-1201",
            "mechanical/Y-2101",
        ),
        formula=_formula,
    )
)
