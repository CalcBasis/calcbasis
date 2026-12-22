"""mechanical/M-2409 — shaft, sleeve and hub pressed into each other."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._press_fit import LAME, friction
from ._strength import optional

CALC_ID = "mechanical/M-2409"
LAYERS = Source(
    title="Three cylinders pressed into each other",
    license_status="own_derivation",
    note="All parts stay elastic, so the pressures of the two joints follow from two linear equations: at each joint the widening of the outer part less "
    "the shrinking of the inner part is the interference. The sleeve feels both pressures. The order of pressing does not matter for the end state.",
)
PARTS = ("shaft", "sleeve", "hub")


def _bore(out: float, inn: float, p_out: float, p_in: float, e: float, nu: float) -> tuple[float, float]:
    """Hoop stress and diametral widening at the inner surface."""
    hoop = (p_in * (out**2 + inn**2) - 2.0 * p_out * out**2) / (out**2 - inn**2)
    return hoop, inn * (hoop + nu * p_in) / e


def _outside(out: float, inn: float, p_out: float, p_in: float, e: float, nu: float) -> tuple[float, float]:
    hoop = (2.0 * p_in * inn**2 - p_out * (out**2 + inn**2)) / (out**2 - inn**2)
    return hoop, out * (hoop + nu * p_out) / e


def _formula(v, ctx):
    d0, d1, d2, d3 = v["shaft_bore"], v["inner_joint"], v["outer_joint"], v["hub_diameter"]
    if not d0 < d1 < d2 < d3:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the diameters do not rise from the shaft bore to the outside of the hub.",
            hint="shaft_bore < inner_joint < outer_joint < hub_diameter.",
        )
    e = [v[f"{part}_modulus"] for part in PARTS]
    nu = [v[f"{part}_poisson"] for part in PARTS]
    gap_1, gap_2 = v["inner_interference"] * 1e-3, v["outer_interference"] * 1e-3
    if gap_1 == gap_2 == 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: there is no interference at all.",
            hint="Give inner_interference, outer_interference or both.",
        )
    # flexibilities: opening of joint 1 and of joint 2 for a unit pressure in joint 1 and in joint 2
    a11 = _bore(d2, d1, 0.0, 1.0, e[1], nu[1])[1] - _outside(d1, d0, 1.0, 0.0, e[0], nu[0])[1]
    a12 = _bore(d2, d1, 1.0, 0.0, e[1], nu[1])[1]
    a21 = -_outside(d2, d1, 0.0, 1.0, e[1], nu[1])[1]
    a22 = _bore(d3, d2, 0.0, 1.0, e[2], nu[2])[1] - _outside(d2, d1, 1.0, 0.0, e[1], nu[1])[1]
    det = a11 * a22 - a12 * a21
    p1, p2 = (gap_1 * a22 - gap_2 * a12) / det, (gap_2 * a11 - gap_1 * a21) / det
    if p1 < 0.0 or p2 < 0.0:  # cannot happen with interferences ≥ 0: a12 and a21 are negative
        raise CalcError("out_of_scope", f"{CALC_ID}: a joint opens.", hint="Give more interference.")
    length = v["joint_length"]
    hoop = {
        "shaft_stress": _bore(d1, d0, p1, 0.0, e[0], nu[0])[0] if d0 > 0.0 else -p1,
        "sleeve_stress": _bore(d2, d1, p2, p1, e[1], nu[1])[0],
        "hub_stress": _bore(d3, d2, 0.0, p2, e[2], nu[2])[0],
    }
    out = {
        "inner_pressure": p1,
        "outer_pressure": p2,
        "inner_pressure_alone": gap_1 / a11,
        "inner_torque": v["friction"] * p1 * math.pi * d1**2 * length / 2e3,
        "outer_torque": v["friction"] * p2 * math.pi * d2**2 * length / 2e3,
        **hoop,
        "sleeve_equivalent": abs(hoop["sleeve_stress"] + p1)
        if hoop["sleeve_stress"] > 0.0
        else max(p1, -hoop["sleeve_stress"]),
        "hub_equivalent": hoop["hub_stress"] + p2,
        "bore_change": _bore(d1, d0, p1, 0.0, e[0], nu[0])[1] * 1e3 if d0 > 0.0 else 0.0,
    }
    out["torque_capacity"] = min(out["inner_torque"], out["outer_torque"])
    if v["yield_strength"] is not None and max(out["sleeve_equivalent"], out["hub_equivalent"]) > v[
        "yield_strength"
    ] * (1.0 + 1e-9):
        ctx.warn("yields", "The sleeve or the hub yields at its bore, so the pressures are lower than calculated.")
    return out


def _elastic(part: str, letter: str) -> tuple[Param, Param]:
    return (
        positive(
            f"{part}_modulus",
            f"Modulus of elasticity of the {part}.",
            "MPa",
            f"E_{letter}",
            default=206000.0,
            default_reason="steel",
        ),
        Param(
            f"{part}_poisson",
            f"Poisson's ratio of the {part}.",
            symbol=f"ν_{letter}",
            default=0.3,
            default_reason="steel",
            hard_min=0.0,
            hard_max=0.5,
        ),
    )


def _fit(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="um", symbol=symbol, default=0.0, default_reason="no interference", hard_min=0.0)


register(
    Calculation(
        id=CALC_ID,
        name="Shaft, sleeve and hub: two press fits in one another",
        version="1.0.0",
        summary="Pressures, torques and stresses when a sleeve sits with interference on a shaft and a hub with interference on the sleeve, also for hollow "
        "shafts and different materials.",
        keywords=(
            "multi-layer press fit",
            "compound cylinder",
            "sleeve between shaft and hub",
            "bushing press fit both sides",
            "double interference fit",
            "nested press fit",
            "多层过盈",
            "套筒过盈",
            "组合圆筒",
            "双层过盈配合",
            "衬套两侧过盈",
        ),
        inputs=(
            Param(
                "shaft_bore",
                "Bore of a hollow shaft.",
                unit="mm",
                symbol="d_0",
                default=0.0,
                default_reason="solid shaft",
                hard_min=0.0,
            ),
            positive("inner_joint", "Diameter of the joint between shaft and sleeve.", "mm", "d_1"),
            positive("outer_joint", "Diameter of the joint between sleeve and hub.", "mm", "d_2"),
            positive("hub_diameter", "Outside diameter of the hub.", "mm", "d_3"),
            positive("joint_length", "Length of both joints.", "mm", "l"),
            _fit("inner_interference", "Interference between shaft and sleeve, before pressing.", "δ_1"),
            _fit("outer_interference", "Interference between sleeve and hub, before pressing.", "δ_2"),
            *_elastic("shaft", "s"),
            *_elastic("sleeve", "m"),
            *_elastic("hub", "h"),
            friction("friction", "Friction coefficient of both joints.", "μ", required=True),
            optional("yield_strength", "Lower yield strength of sleeve and hub, to check them.", "MPa", "R_e"),
        ),
        outputs=(
            Output("torque_capacity", "Torque at which the weaker joint slips.", "N*m", "T"),
            Output("inner_pressure", "Pressure between shaft and sleeve.", "MPa", "p_1"),
            Output("outer_pressure", "Pressure between sleeve and hub.", "MPa", "p_2"),
            Output("inner_pressure_alone", "Pressure on the shaft before the hub is there.", "MPa", "p_10"),
            Output("inner_torque", "Slipping torque of the inner joint.", "N*m", "T_1"),
            Output("outer_torque", "Slipping torque of the outer joint.", "N*m", "T_2"),
            Output("hub_stress", "Hoop stress at the bore of the hub.", "MPa", "σ_h"),
            Output("sleeve_stress", "Hoop stress at the bore of the sleeve.", "MPa", "σ_m"),
            Output("shaft_stress", "Hoop stress at the bore or in the middle of the shaft.", "MPa", "σ_s"),
            Output("hub_equivalent", "Equivalent stress (Tresca) at the bore of the hub.", "MPa", "σ_vh"),
            Output("sleeve_equivalent", "Equivalent stress (Tresca) at the bore of the sleeve.", "MPa", "σ_vm"),
            Output("bore_change", "Change of the bore of the shaft.", "um", "Δ d"),
        ),
        formulas=(
            "a_11·p_1 + a_12·p_2 = δ_1, a_21·p_1 + a_22·p_2 = δ_2",
            "ring with p_i inside and p_a outside, d_i and d_a:",
            "σ_i = [p_i·(d_a² + d_i²) − 2·p_a·d_a²]/(d_a² − d_i²), Δd_i = d_i·(σ_i + ν·p_i)/E",
            "σ_a = [2·p_i·d_i² − p_a·(d_a² + d_i²)]/(d_a² − d_i²), Δd_a = d_a·(σ_a + ν·p_a)/E",
            "T_j = μ·p_j·π·d_j²·l/2, T = min(T_1, T_2)",
        ),
        assumptions=(
            "All parts are equally long and stay elastic.",
            "The interferences are those of the single parts before pressing.",
        ),
        limitations=(
            "Ends, collars and different lengths raise the pressure there; this is not included.",
            "Smoothing of the surfaces takes some micrometres; subtract it from the interferences first.",
        ),
        sources=(LAYERS, LAME),
        related=("mechanical/M-2401", "mechanical/M-2403", "mechanical/M-3403"),
        formula=_formula,
    )
)
