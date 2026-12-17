"""mechanical/V-9304 — nucleate pool boiling coefficient (Rohsenow, Mostinski, Cooper)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-9304"
G = 9.80665
METHODS = ("rohsenow", "mostinski", "cooper")

ROHSENOW = Source(
    title="Rohsenow, W. M., A method of correlating heat transfer data for surface boiling of liquids, "
    "Transactions of the ASME 74 (1952), 969-976",
    license_status="method_cited",
    note="q = μ_l·h_fg·√(g·(ρ_l − ρ_v)/σ)·[c_p·ΔT/(C_sf·h_fg·Pr_l^n)]³, with the constant C_sf of the "
    "liquid-surface pair (about 0.006 to 0.015) and n = 1 for water, 1.7 for other liquids. The paper was "
    "not read; the equation is as coded in the open-source ht library (C. Bell), whose documented example "
    "(water at 1 atm on oxidised aluminium, ΔT = 4.9 K, C_sf = 0.011, n = 1.26: h = 3723.66 W/(m²·K)) is "
    "reproduced as a verification case. Because the heat flux goes with the cube of ΔT/C_sf, an uncertain "
    "C_sf changes the result several-fold; no default is given.",
)
MOSTINSKI = Source(
    title="Mostinski, I. L., Application of the rule of corresponding states for calculation of heat transfer "
    "and critical heat flux, Teploenergetika 4 (1963), 66",
    license_status="method_cited",
    note="h = 0.00417·P_c^0.69·q^0.7·F_P with P_c in kPa, q in W/m² and F_P = 1.8·P_r^0.17 + 4·P_r^1.2 + "
    "10·P_r^10. The paper was not read; the equation is as coded in ht, whose example (water at 1 atm, "
    "ΔT = 4.3 K: 1185.05 W/(m²·K)) is reproduced as a verification case.",
)
COOPER = Source(
    title="Cooper, M. G., Saturation nucleate pool boiling: a simple correlation, Institution of Chemical "
    "Engineers Symposium Series 86 (1984), 785-793",
    license_status="method_cited",
    note="h = 55·P_r^(0.12 − 0.2·log10 R_p)·(−log10 P_r)^(−0.55)·M^(−0.5)·q^0.67 with q in W/m², the "
    "roughness R_p in micrometres and the molar mass M in g/mol. The paper was not read; the equation is as "
    "coded in ht, whose example (water at 1 atm, ΔT = 4.3 K, R_p = 1 μm: 1558.14 W/(m²·K)) is reproduced "
    "as a verification case. Cooper's factor 1.7 for horizontal copper cylinders is not applied.",
)

NEEDS = {
    "rohsenow": (
        "liquid_density",
        "vapour_density",
        "liquid_viscosity",
        "liquid_conductivity",
        "liquid_specific_heat",
        "latent_heat",
        "surface_tension",
        "surface_fluid_coefficient",
        "prandtl_exponent",
    ),
    "mostinski": ("pressure", "critical_pressure"),
    "cooper": ("pressure", "critical_pressure", "molar_mass"),
}


def power_law(constant: float, exponent: float, superheat, flux):
    """h = constant·q^exponent with q = h·ΔT: returns (h, q, ΔT)."""
    if flux is None:
        h = (constant * superheat**exponent) ** (1.0 / (1.0 - exponent))
        return h, h * superheat, superheat
    h = constant * flux**exponent
    return h, flux, flux / h


def mostinski_constant(pressure: float, critical: float) -> float:
    pr = pressure / critical
    return 0.00417 * critical**0.69 * (1.8 * pr**0.17 + 4.0 * pr**1.2 + 10.0 * pr**10)


def cooper_constant(pressure: float, critical: float, molar_mass: float, roughness: float) -> float:
    pr = pressure / critical
    return 55.0 * pr ** (0.12 - 0.2 * math.log10(roughness)) * (-math.log10(pr)) ** -0.55 / math.sqrt(molar_mass)


def _formula(v, ctx):
    method = v["method"]
    superheat, flux = v["wall_superheat"], v["heat_flux"]
    if (superheat is None) == (flux is None):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: give either wall_superheat or heat_flux, not both and not neither.",
            hint="With the wall superheat the heat flux is returned, and the reverse.",
        )
    missing = [name for name in NEEDS[method] if v[name] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: method {method} needs {', '.join(missing)}.",
            hint="Reduced-pressure methods need the pressure data; Rohsenow needs the liquid properties.",
        )
    q = None if flux is None else flux * 1e3  # W/m²
    out = {}
    if method == "rohsenow":
        rho_l, rho_v = v["liquid_density"], v["vapour_density"]
        if rho_v >= rho_l:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the vapour density is not below the liquid density.",
                hint="Check the two densities.",
            )
        mu, k, cp = v["liquid_viscosity"] / 1e3, v["liquid_conductivity"], v["liquid_specific_heat"]
        h_fg, sigma = v["latent_heat"] * 1e3, v["surface_tension"] / 1e3
        prandtl = cp * mu / k
        group = cp / (v["surface_fluid_coefficient"] * h_fg * prandtl ** v["prandtl_exponent"])
        scale = mu * h_fg * math.sqrt(G * (rho_l - rho_v) / sigma) * group**3
        if q is None:
            q = scale * superheat**3
        else:
            superheat = (q / scale) ** (1.0 / 3.0)
        h = q / superheat
        out["liquid_prandtl_number"] = prandtl
    else:
        p, pc = v["pressure"], v["critical_pressure"]
        if p >= pc:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the pressure {p:g} kPa is not below the critical pressure {pc:g} kPa.",
                hint="Nucleate boiling exists only below the critical pressure.",
            )
        pr = p / pc
        out["reduced_pressure"] = pr
        if method == "mostinski":
            h, q, superheat = power_law(mostinski_constant(p, pc), 0.7, superheat, q)
        else:
            constant = cooper_constant(p, pc, v["molar_mass"], v["surface_roughness"])
            h, q, superheat = power_law(constant, 0.67, superheat, q)
            if not 0.001 <= pr <= 0.9:
                ctx.warn(
                    "outside_correlation_range",
                    f"P_r = {pr:.3g} is outside 0.001 to 0.9, the range of Cooper's data.",
                )
    out.update(heat_transfer_coefficient=h, heat_flux=q / 1e3, wall_superheat_result=superheat)
    ctx.warn(
        "check_critical_heat_flux",
        "The correlation holds only in nucleate boiling: keep the heat flux well below the critical heat "
        "flux (mechanical/V-9305). Pool boiling correlations scatter by about ±30 % and more.",
    )
    return out


def _positive(name, text, unit, symbol, **kw):
    return Param(name, text, unit=unit, symbol=symbol, required=False, hard_min=0.0, hard_min_exclusive=True, **kw)


register(
    Calculation(
        id=CALC_ID,
        name="Nucleate pool boiling coefficient (Rohsenow, Mostinski, Cooper)",
        version="1.0.0",
        summary=(
            "Heat transfer coefficient of saturated nucleate pool boiling on a single surface by the "
            "Rohsenow, Mostinski or Cooper correlation, from the wall superheat or from the heat flux, "
            "returning the other of the two."
        ),
        keywords=(
            "nucleate boiling",
            "pool boiling",
            "boiling heat transfer coefficient",
            "Rohsenow",
            "Mostinski",
            "Cooper",
            "kettle reboiler",
            "wall superheat",
            "核态沸腾",
            "池沸腾",
            "沸腾传热系数",
            "沸腾换热",
            "再沸器",
        ),
        inputs=(
            Param(
                "method",
                "rohsenow (liquid properties and a surface-liquid constant), mostinski (reduced pressure only) "
                "or cooper (reduced pressure, molar mass and roughness). No default: the three can differ by "
                "a factor of two or more.",
                kind="choice",
                choices=METHODS,
            ),
            Param(
                "wall_superheat",
                "Wall temperature minus saturation temperature (give this or the heat flux).",
                unit="delta_degC",
                symbol="ΔT_e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=50.0,
                range_reason="Nucleate boiling of common liquids ends at a superheat of some tens of kelvin.",
            ),
            _positive("heat_flux", "Heat flux at the surface (give this or the wall superheat).", "kW/m**2", "q"),
            _positive("pressure", "Absolute pressure (mostinski, cooper).", "kPa", "P"),
            _positive("critical_pressure", "Critical pressure of the fluid (mostinski, cooper).", "kPa", "P_c"),
            _positive("molar_mass", "Molar mass of the fluid (cooper).", "g/mol", "M"),
            Param(
                "surface_roughness",
                "Roughness R_p of the surface (cooper).",
                unit="um",
                symbol="R_p",
                default=1.0,
                default_reason="Cooper's value for a surface of unknown finish",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=0.1,
                soft_max=10.0,
                range_reason="Cooper's correlation covers ordinary technical surfaces.",
            ),
            _positive("liquid_density", "Density of the saturated liquid (rohsenow).", "kg/m**3", "ρ_l"),
            _positive("vapour_density", "Density of the saturated vapour (rohsenow).", "kg/m**3", "ρ_v"),
            _positive("liquid_viscosity", "Dynamic viscosity of the liquid (rohsenow).", "mPa*s", "μ_l"),
            _positive("liquid_conductivity", "Thermal conductivity of the liquid (rohsenow).", "W/(m*K)", "k_l"),
            _positive("liquid_specific_heat", "Specific heat of the liquid (rohsenow).", "J/(kg*K)", "c_p"),
            _positive("latent_heat", "Latent heat of vaporisation (rohsenow).", "kJ/kg", "h_fg"),
            _positive("surface_tension", "Surface tension (rohsenow).", "mN/m", "σ"),
            _positive(
                "surface_fluid_coefficient",
                "Rohsenow's constant C_sf for the liquid and the surface, about 0.006 to 0.015 (0.013 is "
                "often quoted for water on polished copper or stainless steel). No default.",
                "",
                "C_sf",
                soft_min=0.002,
                soft_max=0.03,
                range_reason="Published values of C_sf lie between about 0.0025 and 0.015.",
            ),
            _positive(
                "prandtl_exponent",
                "Exponent n of the liquid Prandtl number: 1.0 for water, 1.7 for other liquids. No default.",
                "",
                "n",
                hard_max=3.0,
            ),
        ),
        outputs=(
            Output("heat_transfer_coefficient", "Boiling heat transfer coefficient.", "W/(m**2*K)", "h"),
            Output("heat_flux", "Heat flux.", "kW/m**2", "q"),
            Output("wall_superheat_result", "Wall superheat.", "delta_degC", "ΔT_e"),
            Output("reduced_pressure", "P/P_c.", "", "P_r", intermediate=True),
            Output("liquid_prandtl_number", "Prandtl number of the liquid.", "", "Pr_l", intermediate=True),
        ),
        formulas=(
            "Rohsenow: q = μ_l·h_fg·√(g·(ρ_l − ρ_v)/σ)·[c_p·ΔT_e/(C_sf·h_fg·Pr_l^n)]³",
            "Mostinski: h = 0.00417·P_c^0.69·q^0.7·(1.8·P_r^0.17 + 4·P_r^1.2 + 10·P_r^10), P_c in kPa",
            "Cooper: h = 55·P_r^(0.12 − 0.2·log10 R_p)·(−log10 P_r)^(−0.55)·M^(−0.5)·q^0.67",
            "h = q/ΔT_e",
        ),
        assumptions=(
            "Saturated pool boiling of a pure liquid on a single clean surface, in the nucleate regime.",
            "Properties at the saturation temperature.",
        ),
        limitations=(
            "Not for mixtures (the coefficient is lower), for tube bundles (convection in the bundle raises "
            "it), for flow boiling inside tubes or for subcooled liquid.",
            "No check that the heat flux is below the critical heat flux; use mechanical/V-9305.",
            "The scatter of pool boiling data is large; surface finish, ageing and fouling change the result.",
        ),
        sources=(ROHSENOW, MOSTINSKI, COOPER),
        related=("mechanical/V-9305", "mechanical/V-9301", "mechanical/V-9008"),
        formula=_formula,
    )
)
