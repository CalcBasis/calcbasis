"""mechanical/P-402 — compressibility factor Z of natural gas from reduced pressure and temperature."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p401_gas_density_flow import PRESSURE_ABS, T0, TEMPERATURE

CALC_ID = "mechanical/P-402"
PSI = 6.894757293168  # kPa per psi
TPR_MIN, TPR_MAX, PPR_MAX = 1.0, 3.0, 30.0
PAPAY_TPR_MIN, PAPAY_PPR_MAX = 1.2, 5.0

# Dranchuk and Abou-Kassem (1975) constants A1 to A11.
DAK = (0.3265, -1.0700, -0.5339, 0.01569, -0.05165, 0.5475, -0.7361, 0.1844, 0.1056, 0.6134, 0.7210)

DAK_SOURCE = Source(
    title="Dranchuk, P.M. and Abou-Kassem, J.H., Calculation of Z Factors for Natural Gases Using Equations of "
    "State, Journal of Canadian Petroleum Technology 14(3), 1975",
    license_status="method_cited",
    note="Eleven-constant equation of state fitted to the Standing-Katz chart; stated range 1.0 ≤ T_pr ≤ 3.0 and "
    "0.2 ≤ p_pr ≤ 30. The paper was not read: the equation and the constants were taken from memory and then "
    "compared, constant by constant, with two independent open implementations (the zFactor R package and the "
    "GasCompressibility-py documentation), which agree.",
    url="https://rdrr.io/cran/zFactor/src/R/Dranchuk-AbouKassem.R",
)
SUTTON = Source(
    title="Sutton, R.P., Compressibility Factors for High-Molecular-Weight Reservoir Gases, SPE 14265, 1985",
    license_status="method_cited",
    note="Pseudo-critical properties from gas gravity: p_pc = 756.8 − 131.0·γ − 3.6·γ² psia, T_pc = 169.2 + "
    "349.5·γ − 74.0·γ² °R, for 0.57 < γ < 1.68. The paper was not read; the two formulas were checked against "
    "course notes (NTNU, Whitson) that quote them with a worked example (γ = 0.65 gives 365 °R and 670 psia).",
    url="https://www.ipt.ntnu.no/~curtis/courses/PVT-Flow/2017-TPG4145/e-notes/Gas-PVT/Ex-2.pdf",
)
PAPAY = Source(
    title="Papay, J., explicit fit of the Standing-Katz chart (1968), as quoted in petroleum engineering texts",
    license_status="method_cited",
    note="Z = 1 − 3.52·p_pr/10^(0.9813·T_pr) + 0.274·p_pr²/10^(0.8157·T_pr). Quoted from memory; neither the "
    "original nor a secondary source was read for it. It is shown only as a hand check, only for T_pr ≥ 1.2 and "
    "p_pr ≤ 5, and a warning is raised when it is more than 5 % away from the main result.",
)


def sutton_pseudo_critical(gravity: float) -> tuple[float, float]:
    """Pseudo-critical pressure in kPa and temperature in K for a gas gravity (air = 1)."""
    p_pc = (756.8 - 131.0 * gravity - 3.6 * gravity**2) * PSI
    t_pc = (169.2 + 349.5 * gravity - 74.0 * gravity**2) / 1.8
    return p_pc, t_pc


def dak_z(p_pr: float, t_pr: float) -> float:
    """Dranchuk-Abou-Kassem Z; the single root of Z = f(ρ_r(Z)) is bracketed and bisected."""
    a1, a2, a3, a4, a5, a6, a7, a8, a9, a10, a11 = DAK
    r1 = a1 + a2 / t_pr + a3 / t_pr**3 + a4 / t_pr**4 + a5 / t_pr**5
    r3 = a6 + a7 / t_pr + a8 / t_pr**2
    r4 = a9 * (a7 / t_pr + a8 / t_pr**2)
    r5 = a10 / t_pr**3

    def residual(z: float) -> float:
        rho = 0.27 * p_pr / (z * t_pr)
        rho2 = rho * rho
        return z - (1.0 + r1 * rho + r3 * rho2 - r4 * rho**5 + r5 * rho2 * (1.0 + a11 * rho2) * math.exp(-a11 * rho2))

    low, high = 0.02, 4.0
    for _ in range(200):
        mid = 0.5 * (low + high)
        if residual(mid) < 0.0:
            low = mid
        else:
            high = mid
    return 0.5 * (low + high)


def papay_z(p_pr: float, t_pr: float) -> float:
    return 1.0 - 3.52 * p_pr / 10.0 ** (0.9813 * t_pr) + 0.274 * p_pr**2 / 10.0 ** (0.8157 * t_pr)


def _formula(v, ctx):
    gravity, p_pc, t_pc = v["specific_gravity"], v["pseudo_critical_pressure"], v["pseudo_critical_temperature"]
    if gravity is None:
        if p_pc is None or t_pc is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: give specific_gravity, or both pseudo_critical_pressure and pseudo_critical_temperature.",
                hint="For a pure gas give its critical pressure and temperature as the pseudo-critical values.",
            )
    else:
        if p_pc is not None or t_pc is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: give specific_gravity or the two pseudo-critical properties, not both.",
                hint="Leave out specific_gravity to use your own pseudo-critical pressure and temperature.",
            )
        p_pc, t_pc = sutton_pseudo_critical(gravity)
    p_pr = v["pressure"] / p_pc
    t_pr = (v["temperature"] + T0) / t_pc
    if not TPR_MIN <= t_pr <= TPR_MAX or p_pr > PPR_MAX:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: reduced temperature {t_pr:.3f} and reduced pressure "
            f"{p_pr:.3f} are outside the fitted range {TPR_MIN:g} ≤ T_pr ≤ {TPR_MAX:g}, p_pr ≤ {PPR_MAX:g}. No "
            "result is returned.",
            hint="Below T_pr = 1 the gas may condense; use an equation of state or measured data for these conditions.",
        )
    z = dak_z(p_pr, t_pr)
    out = {
        "compressibility_factor": z,
        "reduced_pressure": p_pr,
        "reduced_temperature": t_pr,
        "pseudo_critical_pressure_used": p_pc,
        "pseudo_critical_temperature_used": t_pc,
    }
    if t_pr < 1.05 and p_pr > 0.5:
        ctx.warn(
            "near_critical",
            f"Reduced temperature {t_pr:.3f} is close to the critical point, where Z changes steeply and the "
            "fit is least accurate. Treat the result as an estimate.",
        )
    if t_pr >= PAPAY_TPR_MIN and p_pr <= PAPAY_PPR_MAX:
        z_papay = papay_z(p_pr, t_pr)
        out["papay_compressibility_factor"] = z_papay
        if abs(z_papay / z - 1.0) > 0.05:
            ctx.warn(
                "papay_differs",
                f"The explicit Papay estimate ({z_papay:.3f}) is more than 5 % away from the main result "
                f"({z:.3f}); it is inaccurate at low reduced temperature. Use the main result.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gas compressibility factor Z (Standing-Katz fit)",
        version="1.0.0",
        summary=(
            "Compressibility factor Z of natural gas at a pressure and temperature, from the Dranchuk and "
            "Abou-Kassem fit of the Standing-Katz chart. Pseudo-critical properties come from the gas gravity "
            "(Sutton) or are given directly. The explicit Papay estimate is shown as a hand check."
        ),
        keywords=(
            "gas compressibility factor",
            "z factor natural gas",
            "Standing-Katz chart",
            "Dranchuk Abou-Kassem",
            "pseudo-critical pressure Sutton",
            "压缩因子",
            "天然气 Z 因子",
            "拟临界参数",
        ),
        inputs=(
            PRESSURE_ABS,
            TEMPERATURE,
            Param(
                "specific_gravity",
                "Gas gravity relative to air (molar mass over 28.96). Give this to get the pseudo-critical "
                "properties from Sutton's correlation for hydrocarbon gas mixtures.",
                symbol="γ_g",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=0.57,
                soft_max=1.68,
                range_reason="Sutton's correlation was fitted to gases with gravity between 0.57 and 1.68.",
            ),
            Param(
                "pseudo_critical_pressure",
                "Pseudo-critical pressure (absolute) of the gas mixture, or the critical pressure of a pure "
                "gas. Give this with pseudo_critical_temperature instead of specific_gravity.",
                unit="kPa",
                symbol="p_pc",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pseudo_critical_temperature",
                "Pseudo-critical temperature (absolute) of the gas mixture, or the critical temperature of a pure gas.",
                unit="K",
                symbol="T_pc",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("compressibility_factor", "Compressibility factor at the given conditions.", "1", "Z"),
            Output("reduced_pressure", "Pressure over pseudo-critical pressure.", "1", "p_pr"),
            Output("reduced_temperature", "Absolute temperature over pseudo-critical temperature.", "1", "T_pr"),
            Output(
                "papay_compressibility_factor",
                "Explicit Papay estimate, shown for T_pr ≥ 1.2 and p_pr ≤ 5 as a hand check.",
                "1",
                "Z_Papay",
                intermediate=True,
            ),
            Output(
                "pseudo_critical_pressure_used",
                "Pseudo-critical pressure used.",
                "kPa",
                intermediate=True,
            ),
            Output(
                "pseudo_critical_temperature_used",
                "Pseudo-critical temperature used.",
                "K",
                intermediate=True,
            ),
        ),
        formulas=(
            "p_pr = p/p_pc;  T_pr = T/T_pc",
            "p_pc = 756.8 − 131.0·γ_g − 3.6·γ_g² (psia);  T_pc = 169.2 + 349.5·γ_g − 74.0·γ_g² (°R)",
            "Z = 1 + (A1 + A2/T_pr + A3/T_pr³ + A4/T_pr⁴ + A5/T_pr⁵)·ρ_r + (A6 + A7/T_pr + A8/T_pr²)·ρ_r² − "
            "A9·(A7/T_pr + A8/T_pr²)·ρ_r⁵ + A10·(1 + A11·ρ_r²)·(ρ_r²/T_pr³)·exp(−A11·ρ_r²)",
            "ρ_r = 0.27·p_pr/(Z·T_pr)",
            "Z_Papay = 1 − 3.52·p_pr/10^(0.9813·T_pr) + 0.274·p_pr²/10^(0.8157·T_pr)",
        ),
        assumptions=(
            "Corresponding states: Z depends only on the reduced pressure and temperature.",
            "Sweet hydrocarbon gas when the gravity route is used.",
        ),
        limitations=(
            "No correction for hydrogen sulphide, carbon dioxide or nitrogen. For sour or inert-rich gas "
            "correct the pseudo-critical properties first (for example Wichert-Aziz) and give them directly.",
            "Fitted range 1.0 ≤ T_pr ≤ 3.0 and p_pr ≤ 30; outside it no result is returned.",
            "The Standing-Katz chart describes light hydrocarbon mixtures. For hydrogen, helium, steam, "
            "ammonia or refrigerants use a fluid-specific equation of state.",
        ),
        sources=(DAK_SOURCE, SUTTON, PAPAY),
        related=("mechanical/P-401", "mechanical/P-403", "mechanical/P-409"),
        formula=_formula,
    )
)
