"""mechanical/M-5409 — wave spring: one ring, several turns crest to crest, or nested."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import exactly_one, positive
from ._spring import SAINT_VENANT, rectangle
from ._strength import MODULUS

CALC_ID = "mechanical/M-5409"
CURVED = Source(
    title="Wavy ring as a curved beam between crest and trough",
    license_status="own_derivation",
    note="By symmetry there is no torque at a crest or a trough, so the bending moment and the torque of the curved piece follow from equilibrium alone. The deflection is "
    "the derivative of the energy of bending and torsion by the force. For many waves the piece is nearly straight and the torsion vanishes.",
)


def _formula(v, ctx):
    d, b, t = v["mean_diameter"], v["radial_width"], v["thickness"]
    waves, turns, nested = v["waves"], v["turns"], v["nested"]
    if b >= d:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the strip is wider than the mean diameter.",
            hint="radial_width is half of the difference between outer and inner diameter.",
        )
    if b < 2.0 * t:
        ctx.warn("thick_strip", "The strip is less than twice as wide as thick. The spring is then hardly a flat ring.")
    if abs(2.0 * waves - round(2.0 * waves)) > 1e-9:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: {waves:g} waves do not close a ring.",
            hint="Give a whole number of waves, or a half more for turns that lie crest to crest.",
        )
    if turns > 1 and abs(waves - round(waves)) < 1e-9:
        ctx.warn(
            "crest_to_crest",
            "Turns of one strip lie crest to crest only with half a wave more, for example 3.5 waves per turn.",
        )
    alpha = math.pi / waves
    k = math.tan(alpha / 2.0)
    sin2, both = alpha / 2.0 - math.sin(2.0 * alpha) / 4.0, math.sin(alpha) ** 2 / 2.0
    cos2 = alpha / 2.0 + math.sin(2.0 * alpha) / 4.0
    bend = k * k * cos2 - 2.0 * k * both + sin2  # ∫(k·cos θ − sin θ)² dθ
    # ∫(k·sin θ + cos θ − 1)² dθ
    twist = k * k * sin2 + cos2 + alpha + 2.0 * k * both - 2.0 * k * (1.0 - math.cos(alpha)) - 2.0 * math.sin(alpha)
    e, g = v["elastic_modulus"], v["elastic_modulus"] / (2.0 * (1.0 + v["poisson_ratio"]))
    inertia = b * t**3 / 12.0
    polar, modulus = rectangle(b, t)
    r = d / 2.0
    # each crest carries F/N, half to each side
    soft = r**3 / (2.0 * waves) * (bend / (e * inertia) + twist / (g * polar))
    rate = nested / (turns * soft)
    travel = turns * v["wave_height"]
    if exactly_one(CALC_ID, v, "force", "deflection") == "force":
        force = v["force"]
        s = force / rate
    else:
        s = v["deflection"]
        force = rate * s
    if s > travel * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the spring is flat at {travel:.5g} mm and {rate * travel:.5g} N.",
            hint="Use a smaller force or deflection, more turns or higher waves.",
        )
    shear_force = force / nested / (2.0 * waves)
    moment = shear_force * r * k
    torque = shear_force * r * (1.0 / math.cos(alpha / 2.0) - 1.0)
    stress = 6.0 * moment / (b * t**2)
    free = turns * (v["wave_height"] + nested * t)
    out = {
        "force_result": force,
        "deflection_result": s,
        "rate": rate,
        "flat_force": rate * travel,
        "flat_travel": travel,
        "bending_stress": stress,
        "flat_stress": stress * travel / s,
        "torsion_stress": torque / modulus,
        "wave_factor": soft * e * b * t**3 * waves**4 / d**3,
        "free_length": free,
        "loaded_length": free - s,
        "growth": (v["wave_height"] * waves) ** 2 / (4.0 * d),
        "energy": force * s / 2e3,
    }
    if v["allowable_stress"] is not None:
        out["allowable_force"] = force * v["allowable_stress"] / stress
        if stress > v["allowable_stress"] * (1.0 + 1e-9):
            ctx.warn("overstressed", "The bending stress at the crests is above the allowable one.")
    if s > 0.8 * travel * (1.0 + 1e-9):
        ctx.warn(
            "nearly_flat", "Beyond 80 % of the travel real wave springs lie down on their neighbours and get stiffer."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wave spring",
        version="1.0.0",
        summary="Force, deflection, rate and stress of a wave spring: a single wavy ring, several turns crest to crest or nested turns.",
        keywords=(
            "wave spring",
            "wave washer",
            "wavy washer",
            "crest to crest spring",
            "nested wave spring",
            "bearing preload washer",
            "波形弹簧",
            "波形垫圈",
            "波簧",
            "对顶波形弹簧",
        ),
        inputs=(
            positive("mean_diameter", "Mean diameter of the ring.", "mm", "D_m"),
            positive("radial_width", "Radial width of the strip.", "mm", "b"),
            positive("thickness", "Thickness of the strip.", "mm", "t"),
            Param("waves", "Waves on one turn.", symbol="N", required=True, hard_min=2.0, hard_max=40.0),
            positive(
                "wave_height", "Free height of the waves: height of one unloaded turn less the thickness.", "mm", "h"
            ),
            Param(
                "turns",
                "Turns that lie crest to crest.",
                symbol="i",
                whole=True,
                default=1,
                default_reason="single ring",
                hard_min=1,
                hard_max=100,
            ),
            Param(
                "nested",
                "Strips that lie in each other.",
                symbol="n",
                whole=True,
                default=1,
                default_reason="single strip",
                hard_min=1,
                hard_max=10,
            ),
            positive("force", "Force on the spring. Give either force or deflection.", "N", "F", required=False),
            positive("deflection", "Deflection of the whole spring.", "mm", "s", required=False),
            MODULUS,
            Param(
                "poisson_ratio",
                "Poisson's ratio of the strip.",
                symbol="ν",
                default=0.3,
                default_reason="steel",
                hard_min=0.0,
                hard_max=0.5,
            ),
            positive("allowable_stress", "Allowable bending stress.", "MPa", "σ_zul", required=False),
        ),
        outputs=(
            Output("force_result", "Force of the spring.", "N", "F_s"),
            Output("deflection_result", "Deflection of the spring.", "mm", "s_F"),
            Output("rate", "Spring rate.", "N/mm", "R"),
            Output("flat_force", "Force that presses the waves flat.", "N", "F_c"),
            Output("flat_travel", "Deflection until the waves are flat.", "mm", "s_c"),
            Output("bending_stress", "Bending stress at the crests.", "MPa", "σ_b"),
            Output("flat_stress", "Bending stress when the waves are flat.", "MPa", "σ_c"),
            Output("torsion_stress", "Torsional stress half way between crest and trough.", "MPa", "τ"),
            Output("allowable_force", "Force at the allowable stress.", "N", "F_zul"),
            Output("wave_factor", "Factor K in s = K·F·D_m³/(E·b·t³·N⁴) for one turn.", "1", "K"),
            Output("free_length", "Length of the unloaded spring.", "mm", "L_0"),
            Output("loaded_length", "Length of the loaded spring.", "mm", "L"),
            Output("growth", "Growth of the diameter until the waves are flat.", "mm", "Δ D"),
            Output("energy", "Energy stored.", "J", "W"),
        ),
        formulas=(
            "α = π/N, k = tan(α/2), V = F/(2·n·N), r = D_m/2",
            "M(θ) = V·r·(k·cos θ − sin θ), T(θ) = V·r·(k·sin θ + cos θ − 1), θ from the crest",
            "I_b = ∫(k·cos θ − sin θ)² dθ, I_t = ∫(k·sin θ + cos θ − 1)² dθ, both from 0 to α",
            "s_1 = V·r³·[12·I_b/(E·b·t³) + I_t/(G·J)], R = F/(i·s_1), s_c = i·h",
            "σ_b = 6·V·r·k/(b·t²), τ = V·r·[1/cos(α/2) − 1]/W_t",
            "L_0 = i·(h + n·t), ΔD = (h·N)²/(4·D_m)",
        ),
        assumptions=(
            "The strip is thin and narrow against the diameter, and the waves are low.",
            "All crests carry the same force, and the crests of neighbouring turns lie on each other.",
            "The ring can turn and grow freely, without friction.",
        ),
        limitations=(
            "Makers use factors of their own for K. Take the catalogue value for the final choice.",
            "A wide strip is stiffer than the mean diameter suggests.",
            "Leave room for the growth of the diameter in the bore or on the shaft.",
        ),
        sources=(CURVED, SAINT_VENANT),
        related=("mechanical/M-5401", "mechanical/M-3215", "mechanical/M-5009"),
        formula=_formula,
    )
)
