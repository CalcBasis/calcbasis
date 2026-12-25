"""mechanical/Q-3008 — disc friction of an impeller."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import DISC_NASA, ROTATING_FLOW, scope_error

CALC_ID = "mechanical/Q-3008"


def _formula(v, ctx):
    radius = v["disc_diameter"] / 2000.0
    omega = v["speed"] * math.pi / 30.0
    rho, mu = v["density"], v["viscosity"] / 1000.0
    ratio = v["gap"] / 1000.0 / radius
    re = rho * omega * radius**2 / mu
    if not 1e3 <= re <= 1e10:
        raise scope_error(
            CALC_ID, "the Reynolds number is outside 1000 to 1e10.", "Check diameter, speed and viscosity."
        )
    if not 0.005 <= ratio <= 0.5:
        raise scope_error(CALC_ID, "the gap is outside 0.5 % to 50 % of the radius.", "Check gap and disc_diameter.")
    options = (
        math.pi / (ratio * re),
        1.85 * ratio**0.1 / re**0.5,
        0.040 / (ratio ** (1.0 / 6.0) * re**0.25),
        0.051 * ratio**0.1 / re**0.2,
    )
    moment = max(options)
    torque = v["faces"] * 0.5 * moment * rho * omega**2 * radius**5
    tip = omega * radius
    if re > 1e7 or not 0.0127 <= ratio <= 0.217:
        ctx.warn("outside_tests", "The tests cover Reynolds numbers up to 1e7 and gaps of 1.3 % to 22 % of the radius.")
    out = {
        "power": torque * omega,
        "torque": torque,
        "moment_coefficient": moment,
        "reynolds": re,
        "gap_ratio": ratio,
        "regime": options.index(moment) + 1,
        "tip_speed": tip,
        "nasa_power": 0.01356 * rho * tip**3 * (2.0 * radius) ** 2 / (2.0 * re) ** 0.2,
    }
    if v["shaft_power"] is not None:
        out["share"] = torque * omega / 1000.0 / v["shaft_power"]
        if out["share"] >= 1.0:
            raise scope_error(CALC_ID, "the friction alone is more than the shaft power.", "Check shaft_power.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Disc friction of an impeller",
        version="1.0.0",
        summary="Power that the outer faces of an impeller lose by friction against the fluid in the casing, from the four flow regimes of Daily and Nece, with the torque, the heat and the share of the shaft power.",
        keywords=(
            "disc friction",
            "disk friction",
            "windage",
            "rotating disc in housing",
            "Daily and Nece",
            "parasitic loss",
            "圆盘摩擦",
            "轮盘摩擦损失",
            "风摩损失",
            "转盘力矩系数",
            "机械损失",
        ),
        inputs=(
            Param(
                "disc_diameter",
                "Outer diameter of the impeller or disc.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("speed", "Speed.", unit="rpm", symbol="n", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "gap",
                "Axial gap between the disc and the casing wall.",
                unit="mm",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Density of the fluid in the gap.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "viscosity",
                "Dynamic viscosity of the fluid.",
                unit="mPa*s",
                symbol="μ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "faces",
                "Faces that rub on the fluid: two for a closed impeller, one for an open one.",
                symbol="z",
                required=False,
                default=2.0,
                default_reason="closed impeller",
                hard_min=1.0,
                hard_max=2.0,
                whole=True,
            ),
            Param(
                "shaft_power",
                "Shaft power of the machine, for comparison.",
                unit="kW",
                symbol="P",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("power", "Power lost by friction.", "W", "P_d"),
            Output("torque", "Friction torque of all faces.", "N*m", "T"),
            Output("moment_coefficient", "Moment coefficient of one face.", "1", "C_m"),
            Output("reynolds", "Reynolds number with the radius.", "1", "Re"),
            Output("gap_ratio", "Gap over the radius.", "1", "G_s"),
            Output(
                "regime",
                "Flow regime: 1 and 2 are laminar, 3 and 4 turbulent; 1 and 3 have joined boundary layers.",
                "1",
                "j",
            ),
            Output("tip_speed", "Speed of the rim.", "m/s", "u"),
            Output(
                "nasa_power", "Back face of a compressor impeller after NASA TN D-6729, for comparison.", "W", "P_N"
            ),
            Output("share", "Friction over the shaft power.", "1", "x"),
        ),
        formulas=(
            "Re = ρ·ω·R²/μ, G_s = s/R",
            "C_m = max[π/(G_s·Re), 1.85·G_s^0.1/Re^0.5, 0.040/(G_s^(1/6)·Re^0.25), 0.051·G_s^0.1/Re^0.2]",
            "T = z·C_m·ρ·ω²·R⁵/2, P_d = T·ω",
            "P_N = 0.01356·ρ·u³·D²/(ρ·u·D/μ)^0.2",
        ),
        assumptions=(
            "The regime with the largest coefficient governs, which is where the four curves meet.",
            "The faces are smooth and no net flow passes through the gap.",
            "The rim of the disc and the ring gaps are left out.",
        ),
        limitations=(
            "Rough cast faces can take much more than smooth ones in turbulent flow.",
            "Leakage through the gap changes the swirl and with it the friction.",
            "The formula of NASA stands for one open back face with its own margin and gives more than smooth disc tests.",
        ),
        sources=(
            ROTATING_FLOW,
            DISC_NASA,
        ),
        related=(
            "mechanical/Q-3002",
            "mechanical/Q-3009",
            "mechanical/Q-3101",
        ),
        formula=_formula,
    )
)
