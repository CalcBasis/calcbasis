"""mechanical/V-9306 — saturated flow boiling inside tubes by Chen's method."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-9306"
G = 9.80665
VARIANTS = ("chen_edelstein", "chen_bennett")

CHEN = Source(
    title="Chen, J. C., Correlation for boiling heat transfer to saturated fluids in convective flow, "
    "Industrial and Engineering Chemistry Process Design and Development 5 (1966), 322-329; with the "
    "Forster-Zuber nucleate boiling equation and the Dittus-Boelter equation",
    license_status="method_cited",
    note="h = S·h_nb + F·h_l: the liquid-alone convective coefficient h_l (Dittus-Boelter with the liquid "
    "fraction of the flow) raised by the two-phase factor F, plus the Forster-Zuber pool boiling coefficient "
    "h_nb = 0.00122·k_l^0.79·c_p^0.45·ρ_l^0.49·ΔT^0.24·ΔP_sat^0.75/(σ^0.5·μ_l^0.29·h_fg^0.24·ρ_v^0.24) reduced "
    "by the suppression factor S. Chen gave F and S as graphs. Variant chen_edelstein uses the fits "
    "F = (1 + X_tt^(−0.5))^1.78 and S = 0.9622 − 0.5822·atan(Re_l·F^1.25/61 800) (Edelstein, Pérez and Chen, "
    "AIChE Journal 30 (1984), 840); variant chen_bennett uses F multiplied by ((Pr_l + 1)/2)^0.444 and "
    "S = (1 − e^(−z))/z with z = F·h_l·X_0/k_l, X_0 = 0.041·√(σ/(g·(ρ_l − ρ_v))) (Bennett and Chen, AIChE "
    "Journal 26 (1980), 454). None of the papers was read; the equations are as coded in the open-source ht "
    "library (C. Bell), whose documented examples (3289.06 and 4938.28 W/(m²·K)) are reproduced as "
    "verification cases.",
)


def martinelli(x, rho_l, rho_v, mu_l, mu_v):
    """Lockhart-Martinelli parameter for turbulent liquid and turbulent vapour."""
    return ((1.0 - x) / x) ** 0.9 * (rho_v / rho_l) ** 0.5 * (mu_l / mu_v) ** 0.1


def forster_zuber(superheat, dp_sat, k, cp, rho_l, rho_v, mu, sigma, h_fg):
    top = 0.00122 * k**0.79 * cp**0.45 * rho_l**0.49 * superheat**0.24 * dp_sat**0.75
    return top / (sigma**0.5 * mu**0.29 * h_fg**0.24 * rho_v**0.24)


def _formula(v, ctx):
    x = v["vapour_quality"]
    d = v["tube_inside_diameter"] / 1e3
    rho_l, rho_v = v["liquid_density"], v["vapour_density"]
    if rho_v >= rho_l:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the vapour density is not below the liquid density.",
            hint="Check the densities.",
        )
    mu_l, mu_v = v["liquid_viscosity"] / 1e3, v["vapour_viscosity"] / 1e3
    k, cp = v["liquid_conductivity"], v["liquid_specific_heat"]
    sigma, h_fg = v["surface_tension"] / 1e3, v["latent_heat"] * 1e3
    superheat, dp_sat = v["wall_superheat"], v["saturation_pressure_difference"] * 1e3
    flux = v["mass_flow"] / (math.pi / 4.0 * d * d)
    re_l = flux * (1.0 - x) * d / mu_l
    prandtl = cp * mu_l / k
    h_l = 0.023 * re_l**0.8 * prandtl**0.4 * k / d
    xtt = martinelli(x, rho_l, rho_v, mu_l, mu_v)
    factor = (1.0 + xtt**-0.5) ** 1.78
    if v["variant"] == "chen_edelstein":
        suppression = 0.9622 - 0.5822 * math.atan(re_l * factor**1.25 / 6.18e4)
    else:
        factor *= ((prandtl + 1.0) / 2.0) ** 0.444
        z = factor * h_l * 0.041 * math.sqrt(sigma / (G * (rho_l - rho_v))) / k
        suppression = (1.0 - math.exp(-z)) / z
    h_nb = forster_zuber(superheat, dp_sat, k, cp, rho_l, rho_v, mu_l, sigma, h_fg)
    h = suppression * h_nb + factor * h_l
    if re_l < 2300.0:
        ctx.warn(
            "liquid_not_turbulent",
            f"The liquid Reynolds number {re_l:.4g} is below turbulent flow; the Dittus-Boelter part of the "
            "method does not hold.",
        )
    if x > 0.7:
        ctx.warn(
            "high_quality",
            f"At a vapour quality of {x:.2g} the wall may dry out; the method is for the wetted-wall "
            "(annular) region, to a quality of about 0.7.",
        )
    return {
        "heat_transfer_coefficient": h,
        "heat_flux": h * superheat / 1e3,
        "convective_part": factor * h_l,
        "nucleate_part": suppression * h_nb,
        "two_phase_factor": factor,
        "suppression_factor": suppression,
        "martinelli_parameter": xtt,
        "liquid_reynolds_number": re_l,
        "mass_velocity": flux,
    }


def _positive(name, text, unit, symbol, **kw):
    return Param(name, text, unit=unit, symbol=symbol, hard_min=0.0, hard_min_exclusive=True, **kw)


register(
    Calculation(
        id=CALC_ID,
        name="Flow boiling inside tubes (Chen)",
        version="1.0.0",
        summary=(
            "Local heat transfer coefficient of a saturated liquid boiling while it flows inside a tube, by "
            "Chen's superposition of forced convection (enhanced by the vapour) and nucleate boiling "
            "(suppressed by the flow), at a given vapour quality and wall superheat."
        ),
        keywords=(
            "flow boiling",
            "convective boiling",
            "Chen correlation",
            "boiling inside tubes",
            "thermosiphon reboiler",
            "evaporator tube",
            "two-phase heat transfer",
            "管内流动沸腾",
            "流动沸腾",
            "对流沸腾",
            "管内沸腾传热系数",
            "热虹吸再沸器",
        ),
        inputs=(
            Param(
                "variant",
                "chen_edelstein (Chen's graphs as fitted by Edelstein and others) or chen_bennett (Bennett "
                "and Chen's later factors). No default.",
                kind="choice",
                choices=VARIANTS,
            ),
            _positive("mass_flow", "Total mass flow (liquid plus vapour) in one tube.", "kg/s", "ṁ"),
            _positive("tube_inside_diameter", "Inside diameter of the tube.", "mm", "D"),
            Param(
                "vapour_quality",
                "Mass fraction of vapour at the point considered.",
                symbol="x",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.999,
            ),
            _positive("liquid_density", "Density of the saturated liquid.", "kg/m**3", "ρ_l"),
            _positive("vapour_density", "Density of the saturated vapour.", "kg/m**3", "ρ_v"),
            _positive("liquid_viscosity", "Dynamic viscosity of the liquid.", "mPa*s", "μ_l"),
            _positive("vapour_viscosity", "Dynamic viscosity of the vapour.", "mPa*s", "μ_v"),
            _positive("liquid_conductivity", "Thermal conductivity of the liquid.", "W/(m*K)", "k_l"),
            _positive("liquid_specific_heat", "Specific heat of the liquid.", "J/(kg*K)", "c_p"),
            _positive("latent_heat", "Latent heat of vaporisation.", "kJ/kg", "h_fg"),
            _positive("surface_tension", "Surface tension.", "mN/m", "σ"),
            _positive("wall_superheat", "Wall temperature minus saturation temperature.", "delta_degC", "ΔT_e"),
            _positive(
                "saturation_pressure_difference",
                "Vapour pressure at the wall temperature minus vapour pressure at the saturation "
                "temperature (from the vapour pressure curve of the fluid).",
                "kPa",
                "ΔP_sat",
            ),
        ),
        outputs=(
            Output("heat_transfer_coefficient", "Local boiling coefficient.", "W/(m**2*K)", "h"),
            Output("heat_flux", "Heat flux h·ΔT_e.", "kW/m**2", "q"),
            Output("convective_part", "Convective contribution F·h_l.", "W/(m**2*K)", "F·h_l"),
            Output("nucleate_part", "Nucleate boiling contribution S·h_nb.", "W/(m**2*K)", "S·h_nb"),
            Output("two_phase_factor", "Two-phase convection factor.", "", "F", intermediate=True),
            Output("suppression_factor", "Nucleate boiling suppression factor.", "", "S", intermediate=True),
            Output("martinelli_parameter", "Lockhart-Martinelli parameter.", "", "X_tt", intermediate=True),
            Output("liquid_reynolds_number", "Reynolds number of the liquid fraction.", "", "Re_l", intermediate=True),
            Output("mass_velocity", "Mass velocity in the tube.", "kg/(m**2*s)", "G", intermediate=True),
        ),
        formulas=(
            "h = S·h_nb + F·h_l",
            "h_l = 0.023·Re_l^0.8·Pr_l^0.4·k_l/D;  Re_l = G·(1 − x)·D/μ_l",
            "X_tt = ((1 − x)/x)^0.9·(ρ_v/ρ_l)^0.5·(μ_l/μ_v)^0.1;  F = (1 + X_tt^(−0.5))^1.78",
            "h_nb = 0.00122·k_l^0.79·c_p^0.45·ρ_l^0.49·ΔT_e^0.24·ΔP_sat^0.75/(σ^0.5·μ_l^0.29·h_fg^0.24·ρ_v^0.24)",
            "S = 0.9622 − 0.5822·atan(Re_l·F^1.25/61 800)",
        ),
        assumptions=(
            "Saturated boiling of a pure liquid in a vertical tube with a wetted wall (bubbly to annular flow).",
            "Properties at the saturation temperature; the value is local.",
        ),
        limitations=(
            "Not past dry-out, for subcooled boiling, for mixtures (boiling range effects lower the "
            "coefficient) or for horizontal tubes with stratified flow.",
            "The wall superheat is an input: when the heat flux is known instead, iterate on the superheat.",
            "No check against the critical heat flux.",
        ),
        sources=(CHEN,),
        related=("mechanical/V-9304", "mechanical/V-9305", "mechanical/V-9302"),
        formula=_formula,
    )
)
