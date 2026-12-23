"""mechanical/G-7655 — Charpy energy and critical crack size of a steel tension member, after the FHWA fatigue and fracture manual, chapter 3."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7655"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

_KSI = 6.894757293168361  # MPa
_K_US = _KSI * 0.0254**0.5  # MPa·√m in one ksi·√in
_FT_LB = 1.3558179483314004  # J
_EDGE = 1.12


def _formula(v, ctx):
    grade = v["yield_strength"]
    stress = v["stress"] if v["stress"] is not None else grade
    if stress > grade * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the stress is above the yield strength. No result is returned.",
            hint="Enter the largest nominal tensile stress, at most the yield strength.",
        )
    center = v["crack_position"] == "center"
    shape = v["local_factor"] * (1.0 if center else _EDGE)
    # half length for a crack in the middle, full length for a crack at an edge
    size = v["crack_length"] / (2000.0 if center else 1000.0)
    needed = shape * stress * sqrt(pi * size)
    shift = max(0.0, 215.0 - 1.5 * grade / _KSI) / 1.8
    out = {
        "stress_intensity": needed,
        "required_energy": (needed / _K_US / 12.5) ** 2 * _FT_LB,
        "temperature_shift": shift,
        "test_temperature": v["service_temperature"] + 0.75 * shift,
    }
    if shift == 0.0:
        ctx.warn(
            "no_temperature_shift",
            "Steel of this strength shows no temperature shift. Test at the service temperature.",
        )
    energy = v["charpy_energy"]
    if energy is not None:
        toughness = 12.5 * sqrt(energy / _FT_LB) * _K_US
        critical = (toughness / (shape * stress)) ** 2 / pi * 1000.0
        out["toughness"] = toughness
        out["critical_crack"] = 2.0 * critical if center else critical
        out["critical_stress"] = min(toughness / (shape * sqrt(pi * size)), grade)
        out["fracture_ratio"] = needed / toughness
        if needed > toughness:
            ctx.warn("unstable_crack", "The crack is longer than the critical crack at this stress.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Charpy energy and critical crack size of a steel tension member",
        version="1.0.0",
        summary="Impact energy and test temperature that a steel needs to tolerate a crack at the lowest service temperature, and the critical crack size for a measured Charpy energy.",
        keywords=(
            "Charpy V-notch energy required for a crack",
            "critical crack size from Charpy energy",
            "fracture toughness from CVN KId correlation",
            "temperature shift lowest anticipated service temperature",
            "夏比冲击功 断裂韧性 换算",
            "临界裂纹尺寸 脆性断裂 钢结构",
            "冲击试验温度 最低使用温度",
        ),
        inputs=(
            Param("yield_strength", "Yield strength of the steel.", unit="MPa", symbol="F_y", **_POS),
            Param(
                "crack_length",
                "Visible length of the crack that must be tolerated.",
                unit="mm",
                symbol="c",
                default=25.4,
                default_reason="Crack of 1 in, as in the manual.",
                **_POS,
            ),
            Param(
                "crack_position",
                "'center' for a crack through a wide plate away from its edges, 'edge' for a crack that starts at an edge.",
                kind="choice",
                choices=("center", "edge"),
                default="center",
                default_reason="Case of the manual's examples.",
            ),
            Param(
                "stress",
                "Largest nominal tensile stress across the crack. The yield strength is used without it.",
                unit="MPa",
                symbol="σ",
                required=False,
                **_POS,
            ),
            Param(
                "service_temperature",
                "Lowest service temperature.",
                unit="degC",
                symbol="T_s",
                hard_min=-100.0,
                hard_max=60.0,
            ),
            Param(
                "charpy_energy",
                "Measured or specified Charpy V-notch energy at the test temperature.",
                unit="J",
                symbol="CVN",
                required=False,
                **_POS,
            ),
            Param(
                "local_factor",
                "Factor W for local stress from the joint shape and for residual stress.",
                unit="1",
                symbol="W",
                default=1.0,
                default_reason="Plain plate without a stress raiser.",
                **_POS,
            ),
        ),
        outputs=(
            Output("required_energy", "Charpy energy needed for this crack.", "J", "CVN_r"),
            Output("test_temperature", "Test temperature of the Charpy test.", "degC", "T_CVN"),
            Output("critical_crack", "Critical length of the crack, measured like the crack length.", "mm", "c_cr"),
            Output(
                "critical_stress",
                "Stress at which this crack becomes unstable, at most the yield strength.",
                "MPa",
                "σ_cr",
            ),
            Output("fracture_ratio", "Stress intensity over fracture toughness.", "1", "η"),
            Output("stress_intensity", "Stress intensity factor of the crack.", "MPa*m^0.5", "K", intermediate=True),
            Output(
                "toughness",
                "Dynamic fracture toughness from the Charpy energy.",
                "MPa*m^0.5",
                "K_Id",
                intermediate=True,
            ),
            Output(
                "temperature_shift",
                "Temperature shift between static and dynamic loading.",
                "delta_degC",
                "T_sh",
                intermediate=True,
            ),
        ),
        formulas=(
            "K = W·Y·σ·√(π·a); a = c/2 and Y = 1 (center); a = c and Y = 1.12 (edge)",
            "K_Id = 12.5·√CVN, in ksi·√in and ft·lb",
            "CVN_r = (K/12.5)², in the same units",
            "T_sh = 215 − 1.5·F_y ≥ 0, in °F and ksi",
            "T_CVN = T_s + 0.75·T_sh",
            "a_cr = (K_Id/(W·Y·σ))²/π",
            "η = K/K_Id",
        ),
        assumptions=(
            "Linear elastic fracture mechanics. The plate is much wider than the crack.",
            "The loading rate is that of bridge traffic: three quarters of the temperature shift apply.",
        ),
        limitations=(
            "The link between Charpy energy and toughness is an empirical estimate for the lower part of the transition range.",
            "Near the yield strength the plastic zone is large and the elastic model is only a guide.",
            "Not a replacement for the toughness class that the material specification requires.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa(
                "fatigue_fracture", "3.2 and 3.3.3", "Equations 3.2-3 and 3.3.3-1 to 3.3.3-5 with the worked numbers."
            ),
        ),
        related=(
            "mechanical/G-7656",
            "mechanical/G-7195",
            "mechanical/G-7197",
        ),
        formula=_formula,
    )
)
