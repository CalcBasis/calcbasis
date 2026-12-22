"""mechanical/M-4710 — strain wave (harmonic) drive."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive, whole
from ._strength import MODULUS, optional

CALC_ID = "mechanical/M-4710"
WAVE = Source(
    title="Kinematics and rim bending of a strain wave gear",
    license_status="own_derivation",
    note="The wave generator presses the thin cup to an ellipse with the radial deflection w_0·cos 2φ. In one turn of the generator the "
    "cup lags behind the ring by the difference of the teeth. The change of curvature of a thin ring, (w'' + w)/r², gives the bending "
    "stress 3·E·w_0·s/(2·r²).",
)


def _formula(v, ctx):
    flex = whole(CALC_ID, v["teeth_flex"], "the number of teeth of the flexspline", 20)
    ring = whole(CALC_ID, v["teeth_ring"], "the number of teeth of the ring", 20)
    if ring <= flex or (ring - flex) % 2:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the ring has {ring} and the flexspline {flex} teeth.",
            hint="The ring has 2 teeth more than the flexspline (or 4, 6, …), because the ellipse meshes at two places.",
        )
    step = ring - flex
    ratio = -flex / step if v["fixed_part"] == "ring" else ring / step
    lift = v["module"] * step / 2.0 * v["deflection_factor"]
    mean, wall = v["rim_diameter"] / 2.0, v["rim_thickness"]
    if wall > mean / 5.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the rim of {wall:g} mm is not thin against its radius of {mean:g} mm.",
            hint="rim_thickness is the wall under the teeth of the flexspline.",
        )
    bending = 3.0 * v["elastic_modulus"] * lift * wall / (2.0 * mean**2)
    shear = v["output_torque"] * 1e3 / (2.0 * math.pi * mean**2 * wall)
    out = {
        "ratio": ratio,
        "bending_stress": bending,
        "shear_stress": shear,
        "equivalent_stress": math.sqrt(bending**2 + 3.0 * shear**2),
        "radial_deflection": lift,
        "ellipse_long": 2.0 * (mean + lift),
        "ellipse_short": 2.0 * (mean - lift),
        "input_torque": v["output_torque"] / abs(ratio) / (v["efficiency"] / 100.0),
    }
    if v["input_speed"] is not None:
        out["output_speed"] = v["input_speed"] / ratio
        # the ellipse passes every point of the cup twice per turn of the generator relative to the cup
        relative = v["input_speed"] * (1.0 - 1.0 / ratio) if v["fixed_part"] == "ring" else v["input_speed"]
        out["cycle_frequency"] = 2.0 * relative / 60.0
        if v["life_hours"] is not None:
            out["load_cycles"] = out["cycle_frequency"] * 3600.0 * v["life_hours"]
    if v["fatigue_strength"] is not None:
        out["fatigue_safety"] = v["fatigue_strength"] / bending
        out["largest_wall"] = wall * out["fatigue_safety"]
        if out["fatigue_safety"] < 1.0:
            ctx.warn(
                "rim_cracks",
                "The rim breaks from bending, even without any load. Make the wall thinner or the diameter larger.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Harmonic drive ratio and flexspline stress",
        version="1.0.0",
        summary="Ratio, speeds and deflection of a strain wave gear and the alternating bending stress in the rim of its flexspline.",
        keywords=(
            "harmonic drive",
            "strain wave gear",
            "flexspline stress",
            "harmonic drive ratio",
            "wave generator deflection",
            "flexspline fatigue",
            "谐波传动",
            "谐波减速器",
            "柔轮应力",
            "柔轮疲劳",
            "波发生器",
        ),
        inputs=(
            positive("teeth_flex", "Number of teeth of the flexspline.", None, "z_f"),
            positive("teeth_ring", "Number of teeth of the rigid ring.", None, "z_r"),
            Param(
                "fixed_part",
                "ring: the ring stands still, the flexspline drives; flexspline: the cup stands still, the ring drives.",
                kind="choice",
                choices=("ring", "flexspline"),
                default="ring",
                default_reason="usual reducer",
            ),
            positive("module", "Module of the teeth.", "mm", "m"),
            Param(
                "deflection_factor",
                "Radial deflection over the difference of the pitch radii.",
                symbol="k_w",
                default=1.0,
                default_reason="pitch circles touch at the long axis",
                hard_min=0.5,
                hard_max=1.5,
            ),
            positive("rim_diameter", "Mean diameter of the rim under the teeth.", "mm", "d_r"),
            positive("rim_thickness", "Thickness of the rim under the teeth.", "mm", "s"),
            positive("output_torque", "Torque of the output shaft.", "N*m", "T_2"),
            positive(
                "efficiency",
                "Efficiency at this load, from the maker.",
                "percent",
                "η",
                required=False,
                default=100.0,
                default_reason="losses left out",
                hard_max=100.0,
            ),
            MODULUS,
            optional("input_speed", "Speed of the wave generator.", "rpm", "n_1"),
            optional("life_hours", "Hours of running.", "h", "L_h"),
            optional("fatigue_strength", "Fatigue strength of the rim in bending, with notches.", "MPa", "σ_A"),
        ),
        outputs=(
            Output("ratio", "Input over output speed; negative: opposite direction.", "1", "i"),
            Output("output_speed", "Output speed.", "rpm", "n_2"),
            Output("input_torque", "Torque of the wave generator.", "N*m", "T_1"),
            Output("radial_deflection", "Radial deflection at the long axis.", "mm", "w_0"),
            Output("ellipse_long", "Long diameter of the rim.", "mm", "d_max"),
            Output("ellipse_short", "Short diameter of the rim.", "mm", "d_min"),
            Output("bending_stress", "Alternating bending stress of the rim.", "MPa", "σ_a"),
            Output("shear_stress", "Shear stress of the rim from the torque.", "MPa", "τ"),
            Output("equivalent_stress", "Both together.", "MPa", "σ_v"),
            Output("fatigue_safety", "Fatigue strength over bending stress.", "1", "S_D"),
            Output("largest_wall", "Wall at which the bending stress equals the fatigue strength.", "mm", "s_max"),
            Output("cycle_frequency", "Bending cycles per second.", "Hz", "f"),
            Output("load_cycles", "Bending cycles in the life.", "1", "N"),
        ),
        formulas=(
            "ring fixed: i = −z_f/(z_r − z_f); flexspline fixed: i = z_r/(z_r − z_f)",
            "w_0 = k_w·m·(z_r − z_f)/2, r = d_r/2, d_max = 2·(r + w_0), d_min = 2·(r − w_0)",
            "σ_a = 3·E·w_0·s/(2·r²), τ = T_2/(2·π·r²·s), σ_v = √(σ_a² + 3·τ²)",
            "n_2 = n_1/i, T_1 = T_2/(|i|·η)",
            "f = 2·(n_1 − n_2)/60, with n_2 = 0 for a fixed flexspline; N = f·L_h",
            "S_D = σ_A/σ_a, s_max = s·S_D",
        ),
        assumptions=(
            "Two waves: the wave generator is an ellipse, and the rim is a thin ring that follows it.",
            "The teeth do not stiffen the rim. They only raise the stress as notches, which belongs into the fatigue strength.",
        ),
        limitations=(
            "Where the rim runs into the cup the stress is higher; the length of the cup is not looked at.",
            "The life of a bought drive is usually that of the bearing on the wave generator; use the maker's formula.",
            "Tooth skipping at overload and the pressure on the teeth are not checked.",
        ),
        sources=(WAVE,),
        related=("mechanical/M-4709", "mechanical/M-4701", "mechanical/M-4711"),
        formula=_formula,
    )
)
