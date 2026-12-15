"""mechanical/P-801 — heat loss from a bare horizontal pipe: natural convection, wind and radiation."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-801"

STEFAN_BOLTZMANN = 5.670374419e-8  # W/(m²·K⁴), exact from the 2019 SI
R_AIR = 287.05  # J/(kg·K), dry air
G = 9.80665  # m/s²

CHURCHILL_CHU = Source(
    title="Churchill, S.W. and Chu, H.H.S., Correlating equations for laminar and turbulent free convection "
    "from a horizontal cylinder, Int. J. Heat Mass Transfer 18 (1975)",
    license_status="method_cited",
    note="Nu = {0.60 + 0.387·Ra^(1/6)/[1 + (0.559/Pr)^(9/16)]^(8/27)}², for Ra up to about 1e12. The equation "
    "was checked against the implementation in the MIT-licensed 'ht' library; the paper itself was not read.",
)
CHURCHILL_BERNSTEIN = Source(
    title="Churchill, S.W. and Bernstein, M., A correlating equation for forced convection from gases and "
    "liquids to a circular cylinder in crossflow, J. Heat Transfer 99 (1977)",
    license_status="method_cited",
    note="Nu = 0.3 + 0.62·Re^(1/2)·Pr^(1/3)/[1 + (0.4/Pr)^(2/3)]^(1/4)·[1 + (Re/282000)^(5/8)]^(4/5), for "
    "Re·Pr above 0.2. Checked against the 'ht' library; the paper itself was not read.",
)
MIXED = Source(
    title="Combined natural and forced convection, Nu⁴ = Nu_forced⁴ + Nu_natural⁴ for a cylinder in transverse flow",
    license_status="method_cited",
    note="The blending form with exponent 4 for cylinders is the one given in heat transfer textbooks (for "
    "example Incropera and DeWitt, mixed convection). Written from memory; the exponent was not compared with "
    "the book.",
)
AIR_PROPERTIES = Source(
    title="Dry air properties: ideal gas density, Sutherland viscosity and conductivity, quadratic heat capacity",
    license_status="own_derivation",
    note="μ = 1.716e-5·(T/273.15)^1.5·383.55/(T + 110.4) Pa·s; k = 0.0241·(T/273.15)^1.5·467.15/(T + 194) "
    "W/(m·K); c_p = 1002.5 + 275e-6·(T − 200)² J/(kg·K), T in kelvin. Within about 1 % of tabulated dry air "
    "values from 250 to 600 K, which is far inside the scatter of the convection correlations.",
)
RADIATION = Source(
    title="Grey surface radiating to large surroundings, q = ε·σ·(T_s⁴ − T_a⁴)",
    license_status="public_domain",
    note="Stefan-Boltzmann law with the surroundings taken at the air temperature.",
)

SURFACE_DIAMETER = Param(
    "outside_diameter",
    "Outside diameter of the bare pipe.",
    unit="mm",
    symbol="D",
    hard_min=0.0,
    hard_min_exclusive=True,
    soft_max=5000.0,
    range_reason="the cylinder correlations are for pipe-sized cylinders; check the unit.",
)
AMBIENT_TEMPERATURE = Param(
    "ambient_temperature",
    "Temperature of the surrounding air; the surroundings seen by radiation are taken at the same temperature.",
    unit="degC",
    symbol="T_a",
    hard_min=-60.0,
    hard_max=60.0,
    range_reason="the air property fits are intended for ordinary ambient air.",
)
EMISSIVITY = Param(
    "emissivity",
    "Emissivity of the outer surface. Roughly 0.8 to 0.95 for oxidised or painted steel and most non-metallic "
    "coverings, 0.3 to 0.5 for weathered galvanised or stainless cladding, about 0.05 to 0.15 for bright "
    "aluminium cladding. It matters a great deal, so there is no default.",
    unit="1",
    symbol="ε",
    hard_min=0.0,
    hard_max=1.0,
)
WIND_SPEED = Param(
    "wind_speed",
    "Air speed across the pipe. Zero means still air (indoors).",
    unit="m/s",
    symbol="v",
    default=0.0,
    default_reason="still air, the indoor case; outdoors give the design wind speed",
    hard_min=0.0,
    soft_max=40.0,
    range_reason="above storm wind speeds; check the unit.",
)
AIR_PRESSURE = Param(
    "air_pressure",
    "Absolute pressure of the surrounding air.",
    unit="kPa",
    symbol="p_a",
    default=101.325,
    default_reason="standard atmosphere at sea level; lower it for sites at altitude",
    hard_min=30.0,
    hard_max=120.0,
    range_reason="atmospheric air only.",
)


def air_properties(temperature_k: float, pressure_pa: float) -> dict:
    """Density, viscosity, conductivity, heat capacity and Prandtl number of dry air."""
    mu = 1.716e-5 * (temperature_k / 273.15) ** 1.5 * (273.15 + 110.4) / (temperature_k + 110.4)
    k = 0.0241 * (temperature_k / 273.15) ** 1.5 * (273.15 + 194.0) / (temperature_k + 194.0)
    cp = 1002.5 + 275e-6 * (temperature_k - 200.0) ** 2
    rho = pressure_pa / (R_AIR * temperature_k)
    return {"rho": rho, "mu": mu, "k": k, "cp": cp, "pr": mu * cp / k}


def surface_coefficients(
    diameter_m: float, surface_c: float, ambient_c: float, emissivity: float, wind: float, pressure_kpa: float
) -> dict:
    """Convection and radiation coefficients of a horizontal cylinder in air, with the numbers behind them."""
    ts, ta = surface_c + 273.15, ambient_c + 273.15
    film = 0.5 * (ts + ta)
    air = air_properties(film, pressure_kpa * 1e3)
    nu_kin = air["mu"] / air["rho"]
    rayleigh = G / film * abs(ts - ta) * diameter_m**3 / nu_kin**2 * air["pr"]
    nu_nat = (0.60 + 0.387 * rayleigh ** (1.0 / 6.0) / (1.0 + (0.559 / air["pr"]) ** (9.0 / 16.0)) ** (8.0 / 27.0)) ** 2
    reynolds = wind * diameter_m / nu_kin
    if reynolds * air["pr"] >= 0.2:
        nu_forced = (
            0.3
            + 0.62
            * reynolds**0.5
            * air["pr"] ** (1.0 / 3.0)
            / (1.0 + (0.4 / air["pr"]) ** (2.0 / 3.0)) ** (0.25)
            * (1.0 + (reynolds / 282000.0) ** 0.625) ** 0.8
        )
    else:
        nu_forced = 0.0
    nusselt = (nu_nat**4 + nu_forced**4) ** 0.25
    h_conv = nusselt * air["k"] / diameter_m
    h_rad = emissivity * STEFAN_BOLTZMANN * (ts**2 + ta**2) * (ts + ta)
    return {
        "h_conv": h_conv,
        "h_rad": h_rad,
        "h": h_conv + h_rad,
        "rayleigh": rayleigh,
        "reynolds": reynolds,
        "nusselt": nusselt,
        "film": film - 273.15,
    }


def check_rayleigh(rayleigh: float, calc_id: str) -> None:
    if rayleigh > 1.0e12:
        raise CalcError(
            "out_of_scope",
            f"{calc_id} does not apply to these inputs: the Rayleigh number ({rayleigh:.2e}) is above 1e12, the "
            "limit of the natural convection correlation. No result is returned.",
            hint="Check the diameter and its unit.",
        )


def _formula(v, ctx):
    d = v["outside_diameter"] / 1e3
    ts, ta = v["surface_temperature"], v["ambient_temperature"]
    s = surface_coefficients(d, ts, ta, v["emissivity"], v["wind_speed"], v["air_pressure"])
    check_rayleigh(s["rayleigh"], CALC_ID)
    flux = s["h"] * (ts - ta)
    per_length = flux * math.pi * d
    out = {
        "heat_loss_per_length": per_length,
        "heat_flux": flux,
        "convection_coefficient": s["h_conv"],
        "radiation_coefficient": s["h_rad"],
        "radiation_fraction": s["h_rad"] / s["h"],
        "rayleigh_number": s["rayleigh"],
        "reynolds_number": s["reynolds"],
        "film_temperature": s["film"],
    }
    if v["length"] is not None:
        out["heat_loss"] = per_length * v["length"] / 1e3
    if ts > 60.0:
        ctx.warn(
            "hot_surface",
            f"The surface is at {ts:.0f} °C. Bare surfaces above about 60 °C within reach are a burn hazard; see "
            "P-803 for the insulation thickness that brings the surface temperature down.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat loss from a bare pipe",
        version="1.0.0",
        summary=(
            "Heat lost by a bare horizontal pipe to the surrounding air by natural convection, wind and "
            "radiation, for a known surface temperature. Returns the loss per metre, the two heat transfer "
            "coefficients and the share carried by radiation. A surface colder than the air gives a negative "
            "loss, that is a heat gain."
        ),
        keywords=(
            "bare pipe heat loss",
            "uninsulated pipe",
            "natural convection horizontal cylinder",
            "pipe surface heat transfer coefficient",
            "Churchill Chu",
            "Churchill Bernstein",
            "裸管散热",
            "裸管热损失",
            "表面换热系数",
        ),
        inputs=(
            SURFACE_DIAMETER,
            Param(
                "surface_temperature",
                "Temperature of the pipe outer surface. For a bare metal pipe carrying liquid or condensing "
                "steam this is close to the fluid temperature.",
                unit="degC",
                symbol="T_s",
                hard_min=-200.0,
                hard_max=700.0,
                range_reason="the air property fits and the grey-surface model are not intended beyond this range.",
            ),
            AMBIENT_TEMPERATURE,
            EMISSIVITY,
            WIND_SPEED,
            AIR_PRESSURE,
            Param(
                "length",
                "Length of pipe, to get the total loss. Optional.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("heat_loss_per_length", "Heat loss per metre of pipe; negative for a heat gain.", "W/m", "q_l"),
            Output("heat_loss", "Total heat loss over the given length.", "kW", "Q"),
            Output("heat_flux", "Heat loss per unit of surface area.", "W/m**2", "q"),
            Output("convection_coefficient", "Convection coefficient, natural and wind combined.", "W/(m**2*K)", "h_c"),
            Output("radiation_coefficient", "Equivalent radiation coefficient.", "W/(m**2*K)", "h_r"),
            Output("radiation_fraction", "Share of the loss carried by radiation.", "1"),
            Output("rayleigh_number", "Rayleigh number on the diameter.", "1", "Ra", intermediate=True),
            Output("reynolds_number", "Reynolds number of the wind on the diameter.", "1", "Re", intermediate=True),
            Output("film_temperature", "Mean of surface and air temperature.", "degC", "T_f", intermediate=True),
        ),
        formulas=(
            "T_f = (T_s + T_a)/2;  Ra = g·|T_s − T_a|·D³·Pr/(T_f·ν²);  Re = v·D/ν",
            "Nu_n = {0.60 + 0.387·Ra^(1/6)/[1 + (0.559/Pr)^(9/16)]^(8/27)}²",
            "Nu_f = 0.3 + 0.62·Re^(1/2)·Pr^(1/3)/[1 + (0.4/Pr)^(2/3)]^(1/4)·[1 + (Re/282000)^(5/8)]^(4/5)",
            "h_c = (Nu_n⁴ + Nu_f⁴)^(1/4)·k/D",
            "h_r = ε·σ·(T_s² + T_a²)·(T_s + T_a)",
            "q_l = π·D·(h_c + h_r)·(T_s − T_a)",
        ),
        assumptions=(
            "Single horizontal pipe in open air, away from walls and other pipes.",
            "The surroundings seen by radiation are at the air temperature; no solar gain.",
            "Dry air properties are taken at the film temperature and the given pressure.",
            "The surface temperature is uniform and known.",
        ),
        limitations=(
            "Vertical pipes, pipe racks with several lines and pipes in trenches lose heat differently.",
            "Does not find the surface temperature from the fluid side; with gas inside, the wall can be much "
            "cooler than the gas.",
            "Convection correlations of this kind scatter by 20 % or more; the result is an estimate.",
            "Rain, condensation and frost on the surface are not covered.",
        ),
        sources=(CHURCHILL_CHU, CHURCHILL_BERNSTEIN, MIXED, AIR_PROPERTIES, RADIATION),
        related=("mechanical/P-802", "mechanical/P-803"),
        formula=_formula,
    )
)
