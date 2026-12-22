"""mechanical/V-9302 — condensation inside tubes: Shah, Akers-Deans-Crosser, Boyko-Kruzhilin."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-9302"
METHODS = ("shah", "akers", "boyko_kruzhilin")

SHAH = Source(
    title="Shah, M. M., A general correlation for heat transfer during film condensation inside pipes, "
    "International Journal of Heat and Mass Transfer 22 (1979), 547-556",
    license_status="method_cited",
    note="h = h_L·[(1 − x)^0.8 + 3.8·x^0.76·(1 − x)^0.04/P_r^0.38], with h_L from the Dittus-Boelter equation "
    "(0.023·Re^0.8·Pr^0.4) for the whole flow as liquid. The paper was not read; the equation is as coded in "
    "the open-source ht library (C. Bell), whose documented example (2561.26 W/(m²·K)) is reproduced as a "
    "verification case. The range of reduced pressure, 0.002 to 0.44, is that of the paper's abstract, and the "
    "lower limit of 350 on the liquid-only Reynolds number is the author's later recommendation as restated "
    "in his 2009 paper (both found on 2026-12-22).",
)
AKERS = Source(
    title="Akers, W. W., Deans, H. A., and Crosser, O. K., Condensing heat transfer within horizontal tubes, "
    "Chemical Engineering Progress Symposium Series 55(29) (1959), 171-176",
    license_status="method_cited",
    note="An equivalent liquid mass velocity G_e = G·[(1 − x) + x·√(ρ_l/ρ_v)] and Nu = 0.0265·Re_e^0.8·Pr_l^(1/3) "
    "for Re_e above 50 000, 5.03·Re_e^(1/3)·Pr_l^(1/3) below. The paper was not read; as coded in ht, whose "
    "example (7117.24 W/(m²·K)) is reproduced as a verification case.",
)
BOYKO = Source(
    title="Boyko, L. D., and Kruzhilin, G. N., Heat transfer and hydraulic resistance during condensation of "
    "steam in a horizontal tube and in a bundle of tubes, International Journal of Heat and Mass Transfer "
    "10 (1967), 361-373",
    license_status="method_cited",
    note="h = 0.021·(k_l/D)·Re_lo^0.8·Pr_l^0.43·√(1 + x·(ρ_l/ρ_v − 1)). The paper was not read; as coded in ht, "
    "whose example (10 598.66 W/(m²·K), attributed there to Kakaç, Boilers, Evaporators and Condensers, "
    "page 589) is reproduced as a verification case.",
)


def _formula(v, ctx):
    method = v["method"]
    d = v["tube_inside_diameter"] / 1e3
    x = v["vapour_quality"]
    if x >= 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: at a vapour quality of 1 there is no condensate film, and "
            "the in-tube condensation correlations do not apply (Shah's gives zero). No result is returned.",
            hint="For the dry-vapour (desuperheating) zone use a single-phase gas coefficient; for the "
            "condensing zone give a quality below 1.",
        )
    mu, k, cp = v["liquid_viscosity"] / 1e3, v["liquid_conductivity"], v["liquid_specific_heat"]
    flux = v["mass_flow"] / (math.pi / 4.0 * d * d)
    re_lo = flux * d / mu
    prandtl = cp * mu / k
    out = {"mass_velocity": flux, "liquid_only_reynolds_number": re_lo, "liquid_prandtl_number": prandtl}
    if method == "shah":
        p, pc = v["pressure"], v["critical_pressure"]
        if p is None or pc is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: method shah needs pressure and critical_pressure.",
                hint="Give both in absolute units.",
            )
        if p >= pc:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the pressure {p:g} kPa is not below the critical pressure {pc:g} kPa.",
                hint="There is no condensation above the critical pressure.",
            )
        pr = p / pc
        h_l = 0.023 * re_lo**0.8 * prandtl**0.4 * k / d
        h = h_l * ((1.0 - x) ** 0.8 + 3.8 * x**0.76 * (1.0 - x) ** 0.04 / pr**0.38)
        out.update(liquid_only_coefficient=h_l, reduced_pressure=pr)
        if not 0.002 <= pr <= 0.44:
            ctx.warn("outside_correlation_range", f"P_r = {pr:.3g} is outside 0.002 to 0.44, the range of Shah's data.")
        if re_lo < 350.0:
            ctx.warn("low_reynolds_number", f"Re_lo = {re_lo:.4g} is below 350, the lower limit of Shah's data.")
    else:
        rho_l, rho_v = v["liquid_density"], v["vapour_density"]
        if rho_l is None or rho_v is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: method {method} needs liquid_density and vapour_density.",
                hint="Give the saturation densities.",
            )
        if rho_v >= rho_l:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the vapour density is not below the liquid density.",
                hint="Check the two densities.",
            )
        if method == "akers":
            re_e = re_lo * ((1.0 - x) + x * math.sqrt(rho_l / rho_v))
            c, n = (0.0265, 0.8) if re_e > 5e4 else (5.03, 1.0 / 3.0)
            h = c * re_e**n * prandtl ** (1.0 / 3.0) * k / d
            out["equivalent_reynolds_number"] = re_e
        else:
            h = 0.021 * k / d * re_lo**0.8 * prandtl**0.43 * math.sqrt(1.0 + x * (rho_l / rho_v - 1.0))
            if re_lo < 5000.0:
                ctx.warn(
                    "low_reynolds_number",
                    f"Re_lo = {re_lo:.4g}: the correlation is for turbulent flow of the liquid.",
                )
    out["heat_transfer_coefficient"] = h
    return out


def _positive(name, text, unit, symbol, required=True, **kw):
    return Param(name, text, unit=unit, symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=True, **kw)


register(
    Calculation(
        id=CALC_ID,
        name="Condensation inside tubes (Shah, Akers, Boyko-Kruzhilin)",
        version="1.1.0",
        summary=(
            "Local heat transfer coefficient of a pure vapour condensing inside a tube at a given vapour "
            "quality, by the Shah, Akers-Deans-Crosser or Boyko-Kruzhilin correlation, from the mass flow "
            "per tube and the liquid properties."
        ),
        keywords=(
            "condensation inside tubes",
            "in-tube condensation",
            "tube side condensing",
            "Shah correlation",
            "Akers",
            "Boyko Kruzhilin",
            "air cooled condenser",
            "管内冷凝",
            "管内冷凝传热系数",
            "管程冷凝",
            "冷凝器管内",
        ),
        inputs=(
            Param(
                "method",
                "shah (reduced pressure), akers (equivalent liquid flow) or boyko_kruzhilin (homogeneous "
                "density). No default: compare two, they can differ by 50 %.",
                kind="choice",
                choices=METHODS,
            ),
            _positive("mass_flow", "Total mass flow (vapour plus liquid) in one tube.", "kg/s", "ṁ"),
            _positive("tube_inside_diameter", "Inside diameter of the tube.", "mm", "D"),
            Param(
                "vapour_quality",
                "Mass fraction of vapour at the point considered. For a mean over a total condenser use "
                "several qualities and average, or 0.5 as a first estimate. Below 1: at 1 there is no condensate.",
                symbol="x",
                hard_min=0.0,
                hard_max=1.0,
            ),
            _positive("liquid_viscosity", "Dynamic viscosity of the condensate.", "mPa*s", "μ_l"),
            _positive("liquid_conductivity", "Thermal conductivity of the condensate.", "W/(m*K)", "k_l"),
            _positive("liquid_specific_heat", "Specific heat of the condensate.", "J/(kg*K)", "c_p"),
            _positive("liquid_density", "Density of the condensate (akers, boyko_kruzhilin).", "kg/m**3", "ρ_l", False),
            _positive("vapour_density", "Density of the vapour (akers, boyko_kruzhilin).", "kg/m**3", "ρ_v", False),
            _positive("pressure", "Absolute pressure (shah).", "kPa", "P", False),
            _positive("critical_pressure", "Critical pressure of the fluid (shah).", "kPa", "P_c", False),
        ),
        outputs=(
            Output("heat_transfer_coefficient", "Local condensing coefficient.", "W/(m**2*K)", "h"),
            Output("mass_velocity", "Mass velocity in the tube.", "kg/(m**2*s)", "G"),
            Output("liquid_only_reynolds_number", "Reynolds number with all the flow as liquid.", "", "Re_lo"),
            Output("liquid_only_coefficient", "Coefficient with all the flow as liquid (shah).", "W/(m**2*K)", "h_L"),
            Output("equivalent_reynolds_number", "Equivalent Reynolds number (akers).", "", "Re_e", intermediate=True),
            Output("liquid_prandtl_number", "Prandtl number of the condensate.", "", "Pr_l", intermediate=True),
            Output("reduced_pressure", "P/P_c (shah).", "", "P_r", intermediate=True),
        ),
        formulas=(
            "G = ṁ/(π·D²/4);  Re_lo = G·D/μ_l",
            "Shah: h = 0.023·Re_lo^0.8·Pr_l^0.4·(k_l/D)·[(1 − x)^0.8 + 3.8·x^0.76·(1 − x)^0.04/P_r^0.38]",
            "Akers: Re_e = Re_lo·[(1 − x) + x·√(ρ_l/ρ_v)];  Nu = 0.0265·Re_e^0.8·Pr_l^(1/3) (Re_e > 50 000), "
            "else 5.03·Re_e^(1/3)·Pr_l^(1/3)",
            "Boyko-Kruzhilin: h = 0.021·(k_l/D)·Re_lo^0.8·Pr_l^0.43·√(1 + x·(ρ_l/ρ_v − 1))",
        ),
        assumptions=(
            "Pure saturated vapour condensing in annular or shear-controlled flow; properties at saturation.",
            "The value is local, at the stated quality.",
        ),
        limitations=(
            "Not for gravity-controlled (stratified) condensation at low velocity in horizontal tubes, where "
            "Nusselt-type equations apply (mechanical/V-9301), nor for mixtures or vapour with inert gas.",
            "At x = 0 the Shah and Boyko-Kruzhilin values reduce to single-phase liquid flow.",
            "The ranges of validity are quoted from memory.",
        ),
        sources=(SHAH, AKERS, BOYKO),
        related=("mechanical/V-9301", "mechanical/V-9102", "mechanical/V-9008"),
        formula=_formula,
    )
)
