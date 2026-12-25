"""mechanical/Q-5006 — model test of a pump intake: scale, flow and swirl angle."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import INTAKE_MODEL, SIMILITUDE, G

CALC_ID = "mechanical/Q-5006"


LEAST_REYNOLDS, LEAST_WEBER = 30000.0, 120.0


def _formula(v, ctx):
    scale, size = v["scale"], v["throat_diameter"] / 1000.0
    flow = v["flow"] / 3600.0
    real = flow / (math.pi / 4.0 * size**2)
    small, speed, model = size / scale, real / math.sqrt(scale), flow / scale**2.5
    kinematic = v["viscosity"] / 1000.0 / v["density"]
    tension = v["surface_tension"] / 1000.0 / v["density"]
    out = {
        "model_flow": 3600.0 * model,
        "raised_flow": 1.5 * 3600.0 * model,
        "model_diameter": 1000.0 * small,
        "model_velocity": speed,
        "time_ratio": math.sqrt(scale),
        "froude": real / math.sqrt(G * size),
        "reynolds": speed * small / kinematic,
        "weber": speed**2 * small / tension,
        "largest_scale": min(
            (real * size / kinematic / LEAST_REYNOLDS) ** (2.0 / 3.0), math.sqrt(real**2 * size / tension / LEAST_WEBER)
        ),
    }
    if out["reynolds"] <= LEAST_REYNOLDS * (1.0 - 1e-12):
        ctx.warn("low_reynolds", "The Reynolds number is below 30 000: build a larger model.")
    if out["weber"] <= LEAST_WEBER * (1.0 - 1e-12):
        ctx.warn("low_weber", "The Weber number is below 120: build a larger model.")
    if v["submergence"] is not None:
        out["model_submergence"] = v["submergence"] / scale
    if v["meter_speed"] is not None:
        bore = small if v["meter_diameter"] is None else v["meter_diameter"] / 1000.0
        along = model / (math.pi / 4.0 * bore**2)
        angle = math.degrees(math.atan(math.pi * bore * v["meter_speed"] / 60.0 / along))
        out["swirl_angle"] = angle
        if angle > 7.0:
            ctx.warn("swirl", "The swirl angle is above 7 degrees, too much even for a short time.")
        elif angle >= 5.0:
            ctx.warn(
                "swirl_short_time",
                "The swirl angle is not below 5 degrees: allowed only for less than 10 % of the time.",
            )
    elif v["meter_diameter"] is not None:
        raise CalcError(
            "missing_input", f"{CALC_ID}: meter_speed is missing.", hint="Give the speed of the swirl meter."
        )
    if v["velocities"]:
        found = [r["velocity"] for r in v["velocities"]]
        out["velocity_spread"] = (max(found) - min(found)) / (sum(found) / len(found))
        if out["velocity_spread"] > 0.1 + 1e-12:
            ctx.warn("uneven_flow", "The velocities at one radius differ by more than 10 %.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Model test of a pump intake: scale, flow and swirl angle",
        version="1.0.0",
        summary="Flow, velocity and time scale of a Froude model of a pump intake, with its Reynolds and Weber numbers against the least values of the US Army guide specification, the smallest model allowed, and the swirl angle and velocity spread of a test against their limits.",
        keywords=(
            "pump intake model",
            "sump model test",
            "Froude similitude",
            "Reynolds number",
            "Weber number",
            "swirl angle",
            "vortimeter",
            "swirl meter",
            "进水池模型试验",
            "泵站物理模型",
            "弗劳德相似",
            "旋流角",
            "旋度计",
            "模型比尺",
        ),
        inputs=(
            Param(
                "flow",
                "Flow of one pump at full size.",
                unit="m**3/h",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "throat_diameter",
                "Diameter of the throat of the intake at the impeller, full size.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("scale", "Full size length over that of the model.", symbol="λ", hard_min=1.0, hard_max=100.0),
            Param(
                "submergence",
                "Depth of water over the intake, full size.",
                unit="m",
                symbol="S",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Density of the water in the model.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=998.2,
                default_reason="water at 20 °C",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "viscosity",
                "Dynamic viscosity of the water in the model.",
                unit="mPa*s",
                symbol="μ",
                required=False,
                default=1.002,
                default_reason="water at 20 °C",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "surface_tension",
                "Surface tension of the water in the model.",
                unit="mN/m",
                symbol="σ",
                required=False,
                default=72.74,
                default_reason="water at 20 °C",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "meter_speed",
                "Speed of the swirl meter in the model.",
                unit="rpm",
                symbol="n_m",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "meter_diameter",
                "Diameter of the model pipe at the swirl meter. Without it the throat of the model.",
                unit="mm",
                symbol="d_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "velocities",
                "Velocities of the model at points of one radius in the throat.",
                kind="table",
                fields=(Param("velocity", "Velocity.", unit="m/s", symbol="v", hard_min=0.0, hard_min_exclusive=True),),
                min_rows=2,
                max_rows=24,
                required=False,
            ),
        ),
        outputs=(
            Output("model_flow", "Flow of the model.", "m**3/h", "Q_m"),
            Output("raised_flow", "Flow of the model in the runs at 1.5 times the scaled flow.", "m**3/h", "Q_r"),
            Output("model_diameter", "Diameter of the throat in the model.", "mm", "D_m"),
            Output("model_velocity", "Velocity in the throat of the model.", "m/s", "v_m"),
            Output("model_submergence", "Depth over the intake in the model.", "m", "S_m"),
            Output("time_ratio", "Time at full size over that in the model.", "1", "t_r"),
            Output("froude", "Froude number of both.", "1", "Fr"),
            Output("reynolds", "Reynolds number of the model.", "1", "Re"),
            Output("weber", "Weber number of the model.", "1", "We"),
            Output("largest_scale", "Largest scale that keeps both least values.", "1", "λ_m"),
            Output("swirl_angle", "Swirl angle.", "deg", "θ"),
            Output("velocity_spread", "Largest less smallest velocity over their mean.", "1", "s_v"),
        ),
        formulas=(
            "Q_m = Q/λ^2.5, v_m = v/√λ, t_r = √λ",
            "Fr = v/√(g·D)",
            "Re = ρ·v_m·D_m/μ > 30 000",
            "We = ρ·v_m²·D_m/σ > 120",
            "tan θ = π·d_m·n_m/u_m",
        ),
        assumptions=(
            "The model has the same shape as the intake at full size and runs at the same Froude number.",
            "Velocity and diameter in all three numbers are those of the throat, since the specification bases the Froude number on the impeller diameter and does not name a length for the other two.",
        ),
        limitations=(
            "Vortices are judged by eye with dye against the types of ANSI/HI 9.8, and turbulence from the readings over time; neither is part of this calculation.",
            "The specification is for submersible axial and mixed flow pumps of the US Army; other owners set other limits.",
            "The spread is taken from the largest and the smallest velocity over their mean, a reading of the wording that they shall be within 10 percent of each other.",
        ),
        sources=(
            INTAKE_MODEL,
            SIMILITUDE,
        ),
        related=(
            "mechanical/P-346",
            "mechanical/Q-5009",
            "mechanical/Q-5001",
        ),
        formula=_formula,
    )
)
