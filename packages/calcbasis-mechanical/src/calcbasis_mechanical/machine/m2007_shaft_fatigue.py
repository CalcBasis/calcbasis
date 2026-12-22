"""mechanical/M-2007 — shaft under fluctuating bending and torsion: safety factor and diameter."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._shaft import BORE_CHECK, INNER_DIAMETER, OUTER_DIAMETER, nasa_rp1123, section

CALC_ID = "mechanical/M-2007"


def _formula(v, ctx):
    ma, mm, ta, tm = (v[k] * 1e3 for k in ("moment_alternating", "moment_mean", "torque_alternating", "torque_mean"))
    if ma + mm + ta + tm == 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: all loads are zero.", hint="Give a moment or a torque.")
    tensile, yielding = v["tensile_strength"], v["yield_strength"]
    if yielding > tensile:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: yield_strength is above tensile_strength.",
            hint="Check whether the two strengths are swapped.",
        )
    limit = v["fatigue_limit_bending"]
    limit_t = v["fatigue_limit_torsion"]
    if limit_t is None:
        limit_t = limit
        if ta > 0.0:
            ctx.warn(
                "torsion_limit_from_bending",
                "fatigue_limit_torsion is not given; the bending value is used for the alternating torque.",
            )
    d = v["outer_diameter"]
    ratio = v["inner_diameter"] / d
    z = 0.5 * section(d, ratio)[1]
    fatigue = math.hypot(mm / tensile + ma / limit, math.sqrt(0.75) * (tm / yielding + ta / limit_t)) / z
    static = math.hypot(mm + ma, math.sqrt(0.75) * (tm + ta)) / z / yielding
    governing = max(fatigue, static)
    out = {
        "safety_factor_fatigue": 1.0 / fatigue,
        "safety_factor_yield": 1.0 / static,
        "largest_stress": static * yielding,
        "bending_stress_amplitude": ma / z,
        "shear_stress_mean": tm / (2.0 * z),
        "fatigue_limit_torsion_used": limit_t,
    }
    wanted = v["required_safety_factor"]
    if wanted is not None:
        out["required_diameter"] = d * (wanted * governing) ** (1.0 / 3.0)
        if wanted * governing > 1.0:
            ctx.warn(
                "safety_factor_too_low",
                f"The safety factor is {1.0 / governing:.3g}, below the {wanted:g} asked for; the shaft needs an "
                f"outside diameter of {out['required_diameter']:.4g} mm at the same bore ratio.",
            )
    if static > fatigue:
        ctx.warn("yield_governs", "Yielding at the peak load governs, not fatigue.")
    return out


def _load(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="N*m", symbol=symbol, default=0.0, default_reason="no such load", hard_min=0.0)


def _strength(name: str, text: str, symbol: str, required: bool = True) -> Param:
    return Param(
        name, text, unit="MPa", symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=True
    )  # fmt: skip


register(
    Calculation(
        id=CALC_ID,
        name="Shaft fatigue: safety factor and diameter under fluctuating bending and torsion",
        version="1.0.0",
        summary=(
            "Safety factor against fatigue of a solid or hollow shaft whose bending moment and torque each have a "
            "steady and an alternating part, by the distortion energy method, with the safety factor against "
            "yielding at the peak load and the diameter for a required safety factor."
        ),
        keywords=(
            "shaft fatigue",
            "fatigue safety factor",
            "rotating shaft",
            "reversed bending and steady torsion",
            "ASME B106.1M",
            "ASME elliptic",
            "DE-Goodman",
            "shaft diameter fatigue",
            "轴的疲劳强度",
            "疲劳安全系数",
            "轴疲劳校核",
            "转轴",
            "对称循环弯曲",
            "轴径计算",
        ),
        inputs=(
            _load(
                "moment_alternating",
                "Alternating bending moment (amplitude). In a rotating shaft a moment that is fixed in space is "
                "fully alternating.",
                "M_a",
            ),
            _load("moment_mean", "Steady part of the bending moment.", "M_m"),
            _load("torque_alternating", "Alternating torque (amplitude).", "T_a"),
            _load("torque_mean", "Steady part of the torque.", "T_m"),
            OUTER_DIAMETER,
            INNER_DIAMETER,
            _strength(
                "fatigue_limit_bending",
                "Corrected fatigue limit of the section in bending, notch and size included; from mechanical/M-1301.",
                "σ_f",
            ),
            _strength(
                "fatigue_limit_torsion",
                "Corrected fatigue limit with the notch factor of torsion, as a normal stress (optional).",
                "σ_f,t",
                False,
            ),
            _strength("tensile_strength", "Ultimate tensile strength.", "σ_u"),
            _strength("yield_strength", "Yield strength.", "σ_y"),
            Param(
                "required_safety_factor",
                "Safety factor wanted against both fatigue and yielding (optional; gives the diameter).",
                symbol="FS",
                required=False,
                hard_min=1.0,
                hard_max=20.0,
            ),
        ),
        outputs=(
            Output("safety_factor_fatigue", "Safety factor against fatigue.", "1", "n_f"),
            Output("safety_factor_yield", "Safety factor against yielding at the peak load.", "1", "n_y"),
            Output("required_diameter", "Outside diameter for the wanted safety factor.", "mm", "d_req"),
            Output("largest_stress", "Largest nominal equivalent stress.", "MPa", "σ_max"),
            Output("bending_stress_amplitude", "Nominal bending stress amplitude.", "MPa", "σ_a"),
            Output("shear_stress_mean", "Nominal mean shear stress.", "MPa", "τ_m"),
            Output("fatigue_limit_torsion_used", "Limit used for the torque.", "MPa", "σ_f,t", intermediate=True),
        ),
        formulas=(
            "Z = π·d³·[1 − (d_i/d)⁴]/32",
            "m = M_m/σ_u + M_a/σ_f",
            "t = T_m/σ_y + T_a/σ_f,t",
            "n_f = Z/√(m² + ¾·t²)",
            "σ_max = √[(M_m + M_a)² + ¾·(T_m + T_a)²]/Z",
            "n_y = σ_y/σ_max",
            "d_req = d·[FS/min(n_f, n_y)]^(1/3)",
        ),
        assumptions=(
            "Ductile steel, long life (at least 10⁶ cycles), bending and torsion in phase at their peaks.",
            "The stress concentration is inside the fatigue limits; for a ductile steel it is left out of the "
            "steady parts.",
            "The fatigue limits do not change with the diameter; repeat with the new size factor after resizing.",
        ),
        limitations=(
            "Axial force and transverse shear are not included.",
            "Check every critical section: shoulders, keyways, grooves and press fits.",
            "For fewer than 10⁶ cycles or a load spectrum use mechanical/M-1306.",
        ),
        checks=(BORE_CHECK,),
        sources=(
            nasa_rp1123(
                "Eqs. (5), (15), (17) and (18)",
                "d³ = 32·FS·B/π·{(M_m/σ_u + M_a/σ_f)² + ¾·(T_m/σ_y + T_a/σ_f,t)²}^½. With a purely alternating "
                "moment and a steady torque this is eq. (17), the equation the report names as proposed for ASME "
                "B106.1M. The yield check uses the static equation with the peak loads.",
            ),
        ),
        related=("mechanical/M-1301", "mechanical/M-2006", "mechanical/M-1306"),
        formula=_formula,
    )
)
