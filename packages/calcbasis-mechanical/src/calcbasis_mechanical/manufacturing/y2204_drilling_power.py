"""mechanical/Y-2204 — drilling power and torque from the specific cutting force."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import ISCAR, KC1, MC, POWER, WEAR, scope_error, specific_force, spindle_speed

CALC_ID = "mechanical/Y-2204"


def _formula(v, ctx):
    d, d0, feed = v["diameter"], v["pilot_diameter"], v["feed"]
    if d0 >= d:
        raise scope_error(CALC_ID, "the hole is already as wide as the tool.", "Check the two diameters.")
    thickness = feed / v["edges"] * math.sin(math.radians(v["point_angle"] / 2.0))
    kc = specific_force(v["unit_cutting_force"], v["thickness_exponent"], thickness, 0.0, v["force_factor"])
    ring = (d - d0) * (d + d0)
    n = spindle_speed(v["cutting_speed"], d)
    torque = kc * feed * ring / 8000.0
    power = 2.0 * math.pi * n * torque / 60000.0
    out = {
        "chip_thickness": thickness,
        "specific_force": kc,
        "spindle_speed": n,
        "torque": torque,
        "power": power,
        "removal_rate": math.pi * ring * feed * n / 4000.0,
    }
    if v["efficiency"] is not None:
        out["motor_power"] = power / v["efficiency"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Drilling power and torque from the specific cutting force",
        version="1.0.0",
        summary="Torque, power and removal rate in drilling, core drilling and reaming from the specific cutting force of the material, the chip thickness, the point angle and a hole that is already there.",
        keywords=(
            "drilling power",
            "drilling torque",
            "specific cutting force",
            "core drilling",
            "钻削功率",
            "钻削扭矩",
            "扩孔",
            "单位切削力",
        ),
        inputs=(
            Param(
                "diameter",
                "Diameter of the drill or reamer.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pilot_diameter",
                "Diameter of the hole that is there.",
                unit="mm",
                symbol="d_0",
                required=False,
                default=0.0,
                default_reason="solid material",
                hard_min=0.0,
            ),
            Param("feed", "Feed per turn.", unit="mm", symbol="f", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "edges",
                "Number of cutting edges.",
                symbol="z",
                required=False,
                default=2.0,
                default_reason="twist drill",
                hard_min=1.0,
                whole=True,
                hard_max=100.0,
            ),
            Param(
                "point_angle",
                "Point angle of the drill, or twice the angle of the lead edge of a reamer.",
                unit="deg",
                symbol="σ",
                required=False,
                default=118.0,
                default_reason="usual twist drill",
                hard_max=180.0,
                hard_min=1.0,
            ),
            Param("cutting_speed", "Cutting speed.", unit="m/min", symbol="v_c", hard_min=0.0, hard_min_exclusive=True),
            KC1,
            MC,
            WEAR,
            Param(
                "efficiency",
                "Efficiency from motor to spindle.",
                symbol="η",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("chip_thickness", "Chip thickness square to the edge.", "mm", "h"),
            Output("specific_force", "Specific cutting force at this chip thickness.", "MPa", "k_c"),
            Output("spindle_speed", "Spindle speed.", "rpm", "n"),
            Output("torque", "Torque.", "N*m", "M"),
            Output("power", "Cutting power.", "kW", "P"),
            Output("motor_power", "Power of the motor.", "kW", "P_m"),
            Output("removal_rate", "Volume removed per minute.", "cm**3/min", "Q"),
        ),
        formulas=(
            "h = f·sin(σ/2)/z",
            "k_c = K·k_c1·h^(−m_c)",
            "M = k_c·f·(D² − d_0²)/8000",
            "P = 2·π·n·M/60000, P_m = P/η",
            "Q = π·(D² − d_0²)·f·n/4000",
        ),
        assumptions=(
            "The cutting force acts in the middle of each edge, between pilot hole and outer diameter.",
            "The specific force of the material table is used without a correction for the rake angle, which changes along the edge of a drill.",
        ),
        limitations=(
            "Friction of the margins and of chips in the flutes is not included; deep holes need more.",
            "The thrust does not follow from the specific cutting force; see mechanical/Y-2201.",
        ),
        sources=(
            POWER,
            ISCAR,
        ),
        related=(
            "mechanical/Y-1201",
            "mechanical/Y-2201",
            "mechanical/Y-1005",
        ),
        formula=_formula,
    )
)
