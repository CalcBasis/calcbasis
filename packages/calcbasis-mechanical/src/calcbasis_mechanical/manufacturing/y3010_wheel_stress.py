"""mechanical/Y-3010 — rotation stress and bursting speed of a grinding wheel."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import DISC, scope_error, spindle_speed

CALC_ID = "mechanical/Y-3010"


def _formula(v, ctx):
    d, bore, nu, speed = v["wheel_diameter"], v["bore_diameter"], v["poisson_ratio"], v["wheel_speed"]
    if bore >= d:
        raise scope_error(CALC_ID, "the bore is as wide as the wheel.", "Check the two diameters.")
    x = bore / d
    pressure = v["density"] * speed**2 / 1.0e6
    stress = pressure / 4.0 * (3.0 + nu + (1.0 - nu) * x**2)
    out = {
        "spindle_speed": spindle_speed(60.0 * speed, d),
        "bore_stress": stress,
        "radial_stress": pressure * (3.0 + nu) / 8.0 * (1.0 - x) ** 2,
        "rim_stress": pressure / 4.0 * (1.0 - nu + (3.0 + nu) * x**2),
    }
    if v["marked_speed"] is not None and speed > v["marked_speed"] * (1.0 + 1e-9):
        ctx.warn("wheel_too_fast", "The wheel runs faster than marked on it. It may burst: do not use it this way.")
    if v["tensile_strength"] is not None:
        out["stress_reserve"] = v["tensile_strength"] / stress
        out["speed_reserve"] = math.sqrt(out["stress_reserve"])
        out["burst_speed"] = speed * out["speed_reserve"]
        if out["stress_reserve"] <= 1.0:
            ctx.warn("wheel_bursts", "The stress reaches the strength of the wheel.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rotation stress and bursting speed of a grinding wheel",
        version="1.0.0",
        summary="Largest tensile stress at the bore of a rotating grinding wheel, the stress at the speed marked on it, and the bursting speed for a given tensile strength.",
        keywords=(
            "grinding wheel stress",
            "bursting speed",
            "wheel safety",
            "rotating disc",
            "砂轮应力",
            "砂轮破裂",
            "破裂转速",
            "砂轮强度",
        ),
        inputs=(
            Param(
                "wheel_diameter",
                "Outer diameter of the wheel.",
                unit="mm",
                symbol="d_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bore_diameter", "Diameter of the bore.", unit="mm", symbol="d_b", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "density",
                "Density of the wheel, about 2000 to 2500 kg/m³ for bonded aluminium oxide.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "poisson_ratio",
                "Poisson's ratio of the wheel.",
                symbol="ν",
                required=False,
                default=0.2,
                default_reason="usual for ceramic bonds",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "wheel_speed",
                "Speed at the circumference of the wheel.",
                unit="m/s",
                symbol="v_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tensile_strength",
                "Tensile strength of the wheel, from the maker or a bursting test.",
                unit="MPa",
                symbol="R_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "marked_speed",
                "Highest working speed marked on the wheel.",
                unit="m/s",
                symbol="v_max",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("spindle_speed", "Spindle speed.", "rpm", "n"),
            Output("bore_stress", "Hoop stress at the bore, the largest in the wheel.", "MPa", "σ_t"),
            Output("radial_stress", "Largest radial stress, inside the ring.", "MPa", "σ_r"),
            Output("rim_stress", "Hoop stress at the circumference.", "MPa", "σ_o"),
            Output("burst_speed", "Speed at the circumference at which the bore reaches the strength.", "m/s", "v_b"),
            Output("speed_reserve", "Bursting speed over working speed.", "1", "S_v"),
            Output("stress_reserve", "Strength over stress.", "1", "S_σ"),
        ),
        formulas=(
            "σ_t = ρ·v_s²/4·((3 + ν) + (1 − ν)·(d_b/d_s)²)",
            "σ_r = (3 + ν)/8·ρ·v_s²·(1 − d_b/d_s)²",
            "σ_o = ρ·v_s²/4·((1 − ν) + (3 + ν)·(d_b/d_s)²)",
            "v_b = v_s·√(R_m/σ_t)",
            "S_v = v_b/v_s, S_σ = R_m/σ_t",
        ),
        assumptions=("The wheel is a thin, even disc of constant thickness without cracks, free at the bore.",),
        limitations=(
            "This is no permission to run a wheel: the speed marked on it is the limit, and wheels must be sound, guarded and tested as the rules say.",
            "Clamping, heat, side forces and imbalance add to the stress.",
            "The strength of bonded wheels scatters widely.",
        ),
        sources=(DISC,),
        related=(
            "mechanical/M-7311",
            "mechanical/Y-3001",
        ),
        formula=_formula,
    )
)
