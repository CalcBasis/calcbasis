"""mechanical/G-8414 — steel member heating in fire and the design thickness of fire protection, GB 51249-2017
6.1.1, 6.2.1 to 6.2.3, 5.3.1, 5.3.2 and 7.2.8."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8414"
RHO_S = 7850.0  # kg/m³, table 5.1.1
C_S = 600.0  # J/(kg·°C), table 5.1.1
ALPHA_C = 25.0  # W/(m²·°C), 6.2.1
SIGMA = 5.67e-8
T0 = 20.0
STEP = 5.0  # s

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_51249 = Source(
    title="GB 51249-2017, Code for fire safety of steel structures in buildings (建筑钢结构防火技术规范)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="table 5.1.1, 5.3.1, 5.3.2, 6.1.1, 6.2.1 (table 6.2.1), 6.2.2, 6.2.3 and 7.2.8, expressions (5.3.1), "
    "(5.3.2), (6.1.1-1), (6.1.1-2), (6.2.1-1) to (6.2.1-3), (6.2.2-1) to (6.2.2-4), (6.2.3) and (7.2.8-1)",
    note="Steel ρ_s = 7850 kg/m³, c_s = 600 J/(kg·°C) (table 5.1.1). Fire curves: standard T_g − T_g0 = "
    "345·lg(8t + 1), hydrocarbon T_g − T_g0 = 1080(1 − 0.325e^(−t/6) − 0.675e^(−2.5t)), t in min, T_g0 = 20 °C. "
    "Unprotected members: ΔT_s = α/(ρ_s·c_s)·F/V·(T_g − T_s)·Δt, Δt not above 5 s, α = α_c + α_r, α_c = 25 "
    "W/(m²·°C), α_r = ε_r·σ[(T_g + 273)⁴ − (T_s + 273)⁴]/(T_g − T_s), σ = 5.67×10⁻⁸; ε_r by table 6.2.1: 0.7 "
    "for columns heated on four sides, box and lattice girders and beams under a slab with b_f/h < 0.5; 0.5 for "
    "beams with the top flange in the slab or a slab on a top flange with b_f/h ≥ 0.5. Protected members: "
    "ΔT_s = α/(ρ_s·c_s)·F_i/V·(T_g − T_s)·Δt with α = 1/(1 + ρ_i·c_i·d_i·F_i/(2ρ_s·c_s·V))·λ_i/d_i for heavy "
    "protection (2ρ_i·c_i·d_i·F_i > ρ_s·c_s·V), α = 1/R_i for intumescent coatings and α = λ_i/d_i for other light "
    "protection. Light protection in the standard fire: T_s = (√(0.044 + 5.0×10⁻⁵·α·F_i/V) − 0.2)t + T_s0, t in "
    "s, T_s ≤ 700 °C (6.2.3). Design: R_i = 5×10⁻⁵/(((T_d − T_s0)/t_m + 0.2)² − 0.044)·F_i/V (7.2.8-1). "
    "From a standard test: λ_i = d_i/R_i and R_i = 5×10⁻⁵/(((T_s − T_s0)/t_0 + 0.2)² − 0.044)·F_i/V with T_s = "
    "540 °C and t_0 the time to reach it (5.3.1, 5.3.2). Method cited; text not reproduced. Formula images checked "
    "against a public online copy of GB 51249-2017 on 2026-12-21.",
)


def gas_temperature(t_min: float, curve: str) -> float:
    if curve == "standard":
        return T0 + 345.0 * math.log10(8.0 * t_min + 1.0)
    return T0 + 1080.0 * (1.0 - 0.325 * math.exp(-t_min / 6.0) - 0.675 * math.exp(-2.5 * t_min))


def _march(seconds: float, curve: str, coeff) -> tuple[float, float]:
    """Explicit steps of STEP seconds; coeff(tg, ts) returns α·(section factor)/(ρ_s·c_s)."""
    ts, t, peak = T0, 0.0, T0
    while t < seconds - 1e-9:
        dt = min(STEP, seconds - t)
        tg = gas_temperature(t / 60.0, curve)
        if tg != ts:
            ts += coeff(tg, ts) * (tg - ts) * dt
        t += dt
        peak = max(peak, ts)
    return ts, peak


def _test_ratio(dt_rate: float) -> float:
    den = (dt_rate + 0.2) ** 2 - 0.044
    if den <= 0.0:
        raise CalcError(
            "invalid_value",
            "((T − T_s0)/t + 0.2)² − 0.044 is not positive: the temperature rise is too slow for the expression.",
            hint="Check the temperature and the time.",
        )
    return 5e-5 / den


def _formula(v, ctx):
    mode = v["mode"]
    fv = v["section_factor"]
    out = {}
    if mode == "unprotected_heating":
        eps = v["emissivity"]
        tm = v["fire_time"] * 60.0

        def coeff(tg, ts):
            ar = eps * SIGMA * ((tg + 273.0) ** 4 - (ts + 273.0) ** 4) / (tg - ts)
            return (ALPHA_C + ar) * fv / (RHO_S * C_S)

        if fv < 10.0:
            ctx.warn("heavy_member", "F/V < 10 m⁻¹: the temperature is not uniform over the section (6.2).")
        out["steel_temperature"], out["peak_temperature"] = _march(tm, v["fire_curve"], coeff)
        out["gas_temperature"] = gas_temperature(v["fire_time"], v["fire_curve"])
    elif mode == "protected_heating":
        alpha = _protection_alpha(v, ctx, out)

        def coeff(tg, ts):
            return alpha * fv / (RHO_S * C_S)

        tm = v["fire_time"] * 60.0
        out["steel_temperature"], out["peak_temperature"] = _march(tm, v["fire_curve"], coeff)
        out["gas_temperature"] = gas_temperature(v["fire_time"], v["fire_curve"])
    elif mode == "approximate_temperature":
        alpha = _protection_alpha(v, ctx, out, light_only=True)
        ts = (math.sqrt(0.044 + 5.0e-5 * alpha * fv) - 0.2) * v["fire_time"] * 60.0 + T0
        out["steel_temperature"] = ts
        if ts > 700.0:
            ctx.warn("above_700", f"T_s = {ts:.0f} °C: (6.2.3) is limited to 700 °C; use the protected_heating mode.")
    elif mode == "required_protection":
        if v["critical_temperature"] is None:
            raise CalcError("missing_input", "The design needs the critical temperature T_d.",
                            hint="Enter critical_temperature (7.2).")  # fmt: skip
        td = v["critical_temperature"]
        r = _test_ratio((td - T0) / (v["fire_time"] * 60.0)) * fv
        out["required_resistance"] = r
        if v["conductivity"] is not None:
            out["required_thickness"] = v["conductivity"] * r * 1e3
        if td > 700.0:
            ctx.warn("above_700", f"T_d = {td:.0f} °C: (7.2.8) holds up to 700 °C; use 7.2.9 (step method).")
    else:
        if v["test_time"] is None:
            raise CalcError("missing_input", "The test evaluation needs the time t_0 to reach 540 °C.",
                            hint="Enter test_time.")  # fmt: skip
        r = _test_ratio((540.0 - T0) / (v["test_time"] * 60.0)) * fv
        out["required_resistance"] = r
        if v["thickness"] is not None:
            out["conductivity_from_test"] = v["thickness"] / 1e3 / r
    return out


def _protection_alpha(v, ctx, out, light_only=False):
    prot = v["protection"]
    if prot == "intumescent":
        if v["thermal_resistance"] is None:
            raise CalcError("missing_input", "An intumescent coating needs its equivalent thermal resistance R_i.",
                            hint="Enter thermal_resistance (5.3.2, 5.3.3).")  # fmt: skip
        alpha = 1.0 / v["thermal_resistance"]
    else:
        if v["conductivity"] is None or v["thickness"] is None:
            raise CalcError("missing_input", "Insulation needs its equivalent conductivity λ_i and thickness d_i.",
                            hint="Enter conductivity and thickness.")  # fmt: skip
        d = v["thickness"] / 1e3
        alpha = v["conductivity"] / d
        if v["protection_density"] is not None and v["protection_specific_heat"] is not None:
            heat = v["protection_density"] * v["protection_specific_heat"] * d * v["section_factor"]
            out["heat_capacity_ratio"] = 2.0 * heat / (RHO_S * C_S)
            if 2.0 * heat > RHO_S * C_S:
                if light_only:
                    raise CalcError(
                        "out_of_scope",
                        "2ρ_i·c_i·d_i·F_i > ρ_s·c_s·V: the protection is heavy and (6.2.3) is for light protection.",
                        hint="Use the protected_heating mode.",
                    )
                alpha /= 1.0 + heat / (2.0 * RHO_S * C_S)
    out["heat_transfer_coefficient"] = alpha
    return alpha


register(
    Calculation(
        id=CALC_ID,
        name="Steel member heating in fire and fire protection thickness (GB 51249)",
        version="1.0.0",
        summary=(
            "Steel temperature in a standard or hydrocarbon fire by GB 51249-2017 6.2: step-by-step heating of "
            "unprotected members (6.2.1) and members with intumescent coatings, light insulation or heavy "
            "protection (6.2.2), the explicit temperature for light protection (6.2.3), the equivalent thermal "
            "resistance and thickness needed to keep a member below its critical temperature (7.2.8), and the "
            "equivalent conductivity or resistance of a protection from a standard fire test (5.3.1, 5.3.2)."
        ),
        keywords=(
            "fire protection thickness GB 51249",
            "steel temperature standard fire step method",
            "防火保护层厚度 计算 国标",
            "防火涂料 等效热阻 等效热传导系数",
            "无防火保护钢构件 升温",
            "钢构件 火灾 升温 截面形状系数",
        ),
        inputs=(
            Param(
                "mode",
                "unprotected_heating (6.2.1), protected_heating (6.2.2), approximate_temperature (6.2.3), "
                "required_protection (7.2.8) or test_evaluation (5.3.1, 5.3.2).",
                kind="choice",
                choices=(
                    "unprotected_heating",
                    "protected_heating",
                    "approximate_temperature",
                    "required_protection",
                    "test_evaluation",
                ),
            ),
            Param(
                "section_factor",
                "Section factor F/V (unprotected) or F_i/V (protected), surface per unit volume.",
                unit="1/m",
                symbol="F_i/V",
                **_POS,
            ),
            Param("fire_time", "Fire duration t, or the design fire resistance t_m.", unit="min", symbol="t", **_POS),
            Param(
                "fire_curve",
                "Standard (cellulosic) fire (6.1.1-1) or hydrocarbon fire (6.1.1-2), for the step methods.",
                kind="choice",
                choices=("standard", "hydrocarbon"),
                default="standard",
                default_reason="the curve of the standard fire test",
            ),
            Param(
                "emissivity",
                "Resultant emissivity ε_r of table 6.2.1 (0.7 or 0.5).",
                symbol="ε_r",
                default=0.7,
                default_reason="columns heated on four sides, box and lattice girders (table 6.2.1)",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "protection",
                "Intumescent coating (R_i) or insulation such as sprayed coating or board (λ_i, d_i).",
                kind="choice",
                choices=("intumescent", "insulation"),
                default="insulation",
                default_reason="non-intumescent coatings and boards",
            ),
            Param(
                "thermal_resistance",
                "Equivalent thermal resistance R_i of an intumescent coating.",
                unit="m**2*K/W",
                symbol="R_i",
                required=False,
                **_POS,
            ),  # fmt: skip
            Param(
                "conductivity",
                "Equivalent thermal conductivity λ_i of the protection.",
                unit="W/(m*K)",
                symbol="λ_i",
                required=False,
                **_POS,
            ),  # fmt: skip
            Param("thickness", "Protection thickness d_i.", unit="mm", symbol="d_i", required=False, **_POS),
            Param(
                "protection_density",
                "Density ρ_i of the protection (for the heavy check).",
                unit="kg/m**3",
                symbol="ρ_i",
                required=False,
                **_POS,
            ),  # fmt: skip
            Param(
                "protection_specific_heat",
                "Specific heat c_i of the protection.",
                unit="J/(kg*K)",
                symbol="c_i",
                required=False,
                **_POS,
            ),  # fmt: skip
            Param(
                "critical_temperature",
                "Critical temperature T_d of the member (7.2).",
                unit="degC",
                symbol="T_d",
                required=False,
                hard_min=20.0,
                hard_max=1000.0,
                hard_min_exclusive=True,
            ),  # fmt: skip
            Param(
                "test_time",
                "Time t_0 for the test specimen to reach 540 °C (5.3.1, 5.3.2).",
                unit="min",
                symbol="t_0",
                required=False,
                **_POS,
            ),  # fmt: skip
        ),
        outputs=(
            Output("steel_temperature", "Steel temperature T_s at time t.", "degC", "T_s"),
            Output("peak_temperature", "Highest steel temperature up to t.", "degC", "T_m"),
            Output("gas_temperature", "Gas temperature T_g at time t (6.1.1).", "degC", "T_g"),
            Output(
                "required_resistance", "Equivalent thermal resistance R_i (7.2.8-1) or (5.3.2).", "m**2*K/W", "R_i"
            ),  # fmt: skip
            Output("required_thickness", "d_i = λ_i·R_i.", "mm", "d_i"),
            Output("conductivity_from_test", "λ_i = d_i/R_i (5.3.1).", "W/(m*K)", "λ_i"),
            Output("heat_transfer_coefficient", "α of (6.2.2-2) to (6.2.2-4).", "W/(m**2*K)", "α"),
            Output("heat_capacity_ratio", "2ρ_i·c_i·d_i·F_i/(ρ_s·c_s·V); above 1 the protection is heavy.", "1"),
        ),
        formulas=(
            "standard: T_g = T_g0 + 345·lg(8t + 1)",
            "hydrocarbon: T_g = T_g0 + 1080(1 − 0.325e^(−t/6) − 0.675e^(−2.5t))",
            "ΔT_s = α/(ρ_s·c_s)·F/V·(T_g − T_s)·Δt,   ρ_s = 7850 kg/m³,   c_s = 600 J/(kg·K)",
            "unprotected: α = α_c + α_r,   α_c = 25 W/(m²·K)",
            "α_r = ε_r·σ[(T_g + 273)⁴ − (T_s + 273)⁴]/(T_g − T_s)",
            "heavy: α = 1/(1 + ρ_i·c_i·d_i·F_i/(2ρ_s·c_s·V))·λ_i/d_i",
            "intumescent: α = 1/R_i;   other light protection: α = λ_i/d_i",
            "light, standard fire: T_s = (√(0.044 + 5.0×10⁻⁵·α·F_i/V) − 0.2)t + T_s0",
            "R_i = 5×10⁻⁵/(((T_d − T_s0)/t_m + 0.2)² − 0.044)·F_i/V,   d_i = λ_i·R_i",
            "test: R_i = 5×10⁻⁵/(((540 − T_s0)/t_0 + 0.2)² − 0.044)·F_i/V,   λ_i = d_i/R_i",
        ),
        assumptions=(
            "The step methods use Δt = 5 s with the gas temperature at the start of each step; 6.2.1 asks for no "
            "more than 5 s and the commentary to 6.2.2 for no more than 30 s.",
            "Insulation is treated as light protection unless its density and specific heat are entered and "
            "2ρ_i·c_i·d_i·F_i > ρ_s·c_s·V, when (6.2.2-2) is used.",
            "The image of (7.2.8-2) is missing from the copy read; the thickness is taken as d_i = λ_i·R_i, which "
            "follows from α = 1/R_i = λ_i/d_i in (6.2.2-3) and (6.2.2-4).",
            "The initial steel temperature T_s0 and the ambient gas temperature T_g0 are 20 °C.",
            "The commentary tables 10 and 12 to 18 of steel temperatures do not state all their inputs; this step "
            "method with ρ_s·c_s of table 5.1.1 runs up to about 10% hotter than table 14 at 30 to 60 min.",
        ),
        limitations=(
            "Uniform section temperature: members with F/V below 10 m⁻¹ need a numerical method (6.2).",
            "(6.2.3) and (7.2.8) apply to light protection in the standard fire up to 700 °C; other fires should use "
            "the equivalent fire time of 6.1.3, which is not computed here.",
            "The critical temperature T_d is an input (7.2); the strength checks are in G-8413.",
        ),
        sources=(GB_51249,),
        related=("mechanical/G-8413", "mechanical/G-8403", "mechanical/G-8404", "mechanical/G-8411"),
        formula=_formula,
    )
)
