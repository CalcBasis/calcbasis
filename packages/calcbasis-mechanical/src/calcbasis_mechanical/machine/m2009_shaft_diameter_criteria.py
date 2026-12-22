"""mechanical/M-2009 — shaft diameter with notch factors after Goodman, Gerber and Soderberg."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._mean_stress import KALLURI
from ._shaft import BORE_CHECK, INNER_DIAMETER, OUTER_DIAMETER

CALC_ID = "mechanical/M-2009"
ENERGY = Source(
    title="Distortion energy for alternating and mean parts of bending and torsion",
    license_status="own_derivation",
    note="Bending and torsion are combined to an equivalent amplitude and an equivalent mean stress, √(σ² + 3·τ²) each with "
    "the notch factors on every part. Both fall with the third power of the diameter, so the diameter follows from the safety "
    "factor.",
)
CRITERIA = ("goodman", "gerber", "soderberg")


def _safety(criterion: str, amplitude: float, mean: float, limit: float, tensile: float, yielding: float) -> float:
    """Factor by which both stresses may grow."""
    if criterion == "goodman":
        return 1.0 / (amplitude / limit + mean / tensile)
    if criterion == "soderberg":
        return 1.0 / (amplitude / limit + mean / yielding)
    # n·σ_a/σ_f + (n·σ_m/R_m)² = 1, written so that it stays exact for a small mean stress.
    p, q = amplitude / limit, mean / tensile
    return 2.0 / (p + math.sqrt(p * p + 4.0 * q * q))


def _formula(v, ctx):
    d = v["outer_diameter"]
    tensile, yielding, limit = v["tensile_strength"], v["yield_strength"], v["fatigue_limit"]
    if yielding > tensile:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: yield_strength is above tensile_strength.",
            hint="Check whether the two strengths are swapped.",
        )
    modulus = math.pi / 32.0 * d**3 * (1.0 - (v["inner_diameter"] / d) ** 4)
    bend, twist = v["bending_notch_factor"], v["torsion_notch_factor"]
    ma, mm, ta, tm = (v[k] * 1e3 for k in ("moment_alternating", "moment_mean", "torque_alternating", "torque_mean"))
    if ma == mm == ta == tm == 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: all loads are zero.", hint="Give a moment or a torque.")
    root = math.sqrt(0.75)
    amplitude = math.hypot(bend * ma, root * twist * ta) / modulus
    mean = math.hypot(bend * mm, root * twist * tm) / modulus
    peak = math.hypot(ma + mm, root * (ta + tm)) / modulus
    wanted = v["required_safety_factor"]
    out = {"stress_amplitude": amplitude, "mean_stress": mean}
    for name in CRITERIA:
        safety = _safety(name, amplitude, mean, limit, tensile, yielding)
        out[f"safety_{name}"] = safety
        out[f"diameter_{name}"] = d * (wanted / safety) ** (1.0 / 3.0)
    out["safety_yield"] = yielding / peak
    out["diameter_yield"] = d * (wanted * peak / yielding) ** (1.0 / 3.0)
    chosen = v["criterion"]
    out["required_diameter"] = max(out[f"diameter_{chosen}"], out["diameter_yield"])
    out["governing_safety"] = min(out[f"safety_{chosen}"], out["safety_yield"])
    if out["governing_safety"] < wanted * (1.0 - 1e-9):
        ctx.warn("shaft_too_small", "The shaft does not reach the wanted safety factor.")
    if out["safety_yield"] < out[f"safety_{chosen}"]:
        ctx.warn("yield_governs", "Yielding at the peak load governs, not fatigue.")
    return out


def _load(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="N*m", symbol=symbol, default=0.0, default_reason="no such load", hard_min=0.0)


def _notch(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, symbol=symbol, default=1.0, default_reason="smooth shaft", hard_min=1.0, hard_max=10.0)


register(
    Calculation(
        id=CALC_ID,
        name="Shaft diameter by Goodman, Gerber and Soderberg",
        version="1.0.0",
        summary="Safety factor and diameter of a notched shaft under alternating and steady bending and torsion, side by side for the "
        "Goodman, Gerber and Soderberg lines and for yielding.",
        keywords=(
            "shaft diameter goodman",
            "de-goodman",
            "de-gerber",
            "de-soderberg",
            "shaft design fatigue criteria",
            "轴径 古德曼",
            "格伯准则轴径",
            "索德伯格准则",
            "变形能疲劳轴径",
        ),
        inputs=(
            _load(
                "moment_alternating",
                "Alternating bending moment; a steady moment on a rotating shaft alternates.",
                "M_a",
            ),
            _load("moment_mean", "Steady part of the bending moment.", "M_m"),
            _load("torque_alternating", "Alternating torque.", "T_a"),
            _load("torque_mean", "Steady part of the torque.", "T_m"),
            OUTER_DIAMETER,
            INNER_DIAMETER,
            _notch("bending_notch_factor", "Fatigue notch factor for bending.", "K_f"),
            _notch("torsion_notch_factor", "Fatigue notch factor for torsion.", "K_fs"),
            positive(
                "fatigue_limit", "Fatigue limit with size, surface and reliability, without the notch.", "MPa", "σ_f"
            ),
            positive("tensile_strength", "Tensile strength.", "MPa", "R_m"),
            positive("yield_strength", "Yield strength.", "MPa", "R_e"),
            Param(
                "criterion",
                "Line that decides the required diameter.",
                kind="choice",
                choices=CRITERIA,
                default="goodman",
                default_reason="safe for ductile steel without being as strict as Soderberg",
            ),
            Param(
                "required_safety_factor",
                "Wanted safety factor.",
                symbol="S",
                default=1.5,
                default_reason="a common value when loads and material are known; set your own",
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output(
                "required_diameter",
                "Outside diameter for the chosen line and yielding, same bore ratio.",
                "mm",
                "d_req",
            ),
            Output("governing_safety", "Smaller safety factor of the chosen line and yielding.", "1", "n_min"),
            Output("safety_goodman", "Safety factor by Goodman.", "1", "n_G"),
            Output("safety_gerber", "Safety factor by Gerber.", "1", "n_P"),
            Output("safety_soderberg", "Safety factor by Soderberg.", "1", "n_S"),
            Output("safety_yield", "Safety factor against yielding at the peak load.", "1", "n_y"),
            Output("diameter_goodman", "Diameter by Goodman.", "mm", "d_G"),
            Output("diameter_gerber", "Diameter by Gerber.", "mm", "d_P"),
            Output("diameter_soderberg", "Diameter by Soderberg.", "mm", "d_S"),
            Output("diameter_yield", "Diameter for yielding.", "mm", "d_y"),
            Output("stress_amplitude", "Equivalent stress amplitude with notch factors.", "MPa", "σ_a"),
            Output("mean_stress", "Equivalent mean stress with notch factors.", "MPa", "σ_m"),
        ),
        formulas=(
            "Z = π·d³·(1 − (d_i/d)⁴)/32",
            "σ_a = √((K_f·M_a)² + ¾·(K_fs·T_a)²)/Z",
            "σ_m = √((K_f·M_m)² + ¾·(K_fs·T_m)²)/Z",
            "1/n_G = σ_a/σ_f + σ_m/R_m, 1/n_S = σ_a/σ_f + σ_m/R_e",
            "n_P·σ_a/σ_f + (n_P·σ_m/R_m)² = 1",
            "n_y = R_e·Z/√((M_a + M_m)² + ¾·(T_a + T_m)²)",
            "d_G = d·(S/n_G)^(1/3), the others in the same way",
            "d_req = max(diameter of the chosen line, d_y)",
        ),
        assumptions=(
            "Ductile steel, more than about 10⁶ cycles; the parts of bending and torsion peak together.",
            "Notch factors and fatigue limit do not change with the diameter. Repeat with new values after a large change.",
            "The notch factors also act on the mean stresses, on the safe side. Yielding is checked with nominal stress.",
        ),
        limitations=(
            "Axial force and shear force are not included.",
            "Goodman and Gerber alone do not exclude yielding in the first cycle; see n_y.",
        ),
        checks=(BORE_CHECK,),
        sources=(ENERGY, KALLURI),
        related=("mechanical/M-2003", "mechanical/M-2007", "mechanical/M-1301", "mechanical/M-1303"),
        formula=_formula,
    )
)
