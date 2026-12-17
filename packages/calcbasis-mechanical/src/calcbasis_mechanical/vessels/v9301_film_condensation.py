"""mechanical/V-9301 — laminar film condensation on vertical surfaces and horizontal tubes (Nusselt)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-9301"

G = 9.80665
GEOMETRIES = ("vertical", "horizontal_tube")

NUSSELT = Source(
    title="Nusselt, W., Die Oberflächenkondensation des Wasserdampfes, Zeitschrift des VDI 60 (1916), 541-546 "
    "and 569-575; as given in heat transfer texts (Incropera and DeWitt, chapter 10; Kern, chapter 12)",
    license_status="method_cited",
    note="Mean coefficient of laminar film condensation of a pure saturated vapour: "
    "h = C·[ρ_l·(ρ_l − ρ_v)·g·h_fg·k_l³/(μ_l·ΔT·X)]^(1/4), with C = 2√2/3 = 0.943 and X the height for a "
    "vertical plate or tube, and C = 0.729 and X the outside diameter for a horizontal tube (0.725 in "
    "Nusselt's paper and older texts). For N tubes above one another Nusselt's idealised result divides by "
    "N^(1/4); Kern's N^(1/6) fits practice better and is used here. The optional correction of the latent "
    "heat for subcooling of the film, h'_fg = h_fg + 0.68·c_p·ΔT, is Rohsenow's. The paper and books were "
    "not read for this entry. Checked on 2026-12-17 against the documented example of the open-source ht "
    "library (Nusselt_laminar: 1482.2064 W/(m²·K), from Hewitt, Shires and Bott, Process Heat Transfer).",
    url="https://ht.readthedocs.io/en/release/ht.condensation.html",
)


def _formula(v, ctx):
    t_sat, t_wall = v["saturation_temperature"], v["wall_temperature"]
    dt = t_sat - t_wall
    if dt <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the wall ({t_wall:g} °C) is not colder than the "
            f"saturation temperature ({t_sat:g} °C), so nothing condenses. No result is returned.",
            hint="wall_temperature is the temperature of the surface the vapour touches.",
        )
    rho_l, rho_v = v["liquid_density"], v["vapour_density"]
    if rho_v >= rho_l:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the vapour density ({rho_v:g}) is not below the liquid density ({rho_l:g} kg/m³).",
            hint="Check that the two densities are not exchanged.",
        )
    k, mu = v["liquid_conductivity"], v["liquid_viscosity"] * 1e-3
    h_fg = v["latent_heat"] * 1e3
    if v["liquid_specific_heat"] is not None:
        h_fg += 0.68 * v["liquid_specific_heat"] * dt
    vertical = v["geometry"] == "vertical"
    rows = 1
    if vertical:
        if v["height"] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: a vertical surface needs height.", hint="Give the cooled height."
            )
        size, constant = v["height"], 2.0 * math.sqrt(2.0) / 3.0
    else:
        if v["tube_outside_diameter"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a horizontal tube needs tube_outside_diameter.",
                hint="Give the outside diameter of the tube.",
            )
        size, constant = v["tube_outside_diameter"] / 1e3, 0.729
        rows = int(v["tube_rows"]) if v["tube_rows"] is not None else 1
    single = constant * (rho_l * (rho_l - rho_v) * G * h_fg * k**3 / (mu * dt * size)) ** 0.25
    h = single * rows ** (-1.0 / 6.0)
    flux = h * dt
    # Condensate per unit width at the bottom of a vertical surface, or per unit length from the lowest tube.
    if vertical:
        drain = flux * size / h_fg
        reynolds = 4.0 * drain / mu
    else:
        drain = flux * math.pi * size * rows / h_fg
        reynolds = 2.0 * drain / mu  # the film runs down both sides of the tube
    if vertical and reynolds > 1800.0:
        ctx.warn(
            "turbulent_film",
            f"The film Reynolds number at the bottom is {reynolds:.4g}, above about 1800: the film is "
            "turbulent there and the real coefficient is higher than this laminar value.",
        )
    elif vertical and reynolds > 30.0:
        ctx.warn(
            "wavy_film",
            f"The film Reynolds number at the bottom is {reynolds:.4g}, above about 30: the film is wavy and "
            "the real coefficient is higher than Nusselt's, typically by 10 to 20 %; the result is on the "
            "safe side.",
        )
    return {
        "heat_transfer_coefficient": h,
        "heat_flux": flux,
        "condensate_rate": drain,
        "film_reynolds_number": reynolds,
        "single_tube_coefficient": single,
        "effective_latent_heat": h_fg / 1e3,
    }


def _positive(name: str, text: str, unit: str, symbol: str, required: bool = True) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=True)


register(
    Calculation(
        id=CALC_ID,
        name="Film condensation (Nusselt): vertical surfaces and horizontal tubes",
        version="1.0.0",
        summary=(
            "Mean heat transfer coefficient of laminar film condensation of a pure saturated vapour by "
            "Nusselt's theory, on a vertical plate or tube and on a horizontal tube or a column of "
            "horizontal tubes, with the heat flux and the condensate rate."
        ),
        keywords=(
            "film condensation",
            "Nusselt condensation",
            "condensing coefficient",
            "condenser heat transfer",
            "horizontal tube condensation",
            "vertical tube condensation",
            "膜状冷凝",
            "冷凝传热系数",
            "努塞尔特",
            "冷凝器",
            "水平管冷凝",
            "竖管冷凝",
        ),
        inputs=(
            Param(
                "geometry",
                "vertical (plate, or tube with condensation inside or outside) or horizontal_tube "
                "(condensation on the outside).",
                kind="choice",
                choices=GEOMETRIES,
            ),
            Param(
                "saturation_temperature",
                "Saturation temperature of the vapour at its pressure.",
                unit="degC",
                symbol="T_sat",
                hard_min=-273.15,
                hard_max=2000.0,
            ),
            Param(
                "wall_temperature",
                "Temperature of the surface the vapour condenses on.",
                unit="degC",
                symbol="T_w",
                hard_min=-273.15,
                hard_max=2000.0,
            ),
            _positive("liquid_density", "Density of the condensate.", "kg/m**3", "ρ_l"),
            _positive("vapour_density", "Density of the vapour.", "kg/m**3", "ρ_v"),
            _positive("liquid_conductivity", "Thermal conductivity of the condensate.", "W/(m*K)", "k_l"),
            _positive("liquid_viscosity", "Dynamic viscosity of the condensate.", "mPa*s", "μ_l"),
            _positive("latent_heat", "Latent heat of condensation at the saturation temperature.", "kJ/kg", "h_fg"),
            _positive("height", "Cooled height of the vertical surface (vertical only).", "m", "L", required=False),
            _positive(
                "tube_outside_diameter",
                "Outside diameter of the horizontal tube (horizontal_tube only).",
                "mm",
                "d_o",
                required=False,
            ),
            Param(
                "tube_rows",
                "Number of horizontal tubes above one another in a vertical column (optional; 1 when not "
                "given). For a circular bundle about two thirds of the tubes on the centre line.",
                unit="1",
                symbol="N",
                whole=True,
                required=False,
                hard_min=1.0,
                hard_max=200.0,
            ),
            _positive(
                "liquid_specific_heat",
                "Specific heat of the condensate (optional; adds the subcooling of the film to the latent heat).",
                "J/(kg*K)",
                "c_p",
                required=False,
            ),
        ),
        outputs=(
            Output("heat_transfer_coefficient", "Mean condensing coefficient.", "W/(m**2*K)", "h"),
            Output("heat_flux", "Mean heat flux, h·(T_sat − T_w).", "W/m**2", "q"),
            Output(
                "condensate_rate",
                "Condensate leaving the bottom, per metre of width (vertical) or per metre of tube length "
                "(horizontal, whole column).",
                "kg/(m*s)",
                "Γ",
            ),
            Output("film_reynolds_number", "Film Reynolds number at the bottom.", "1", "Re_f"),
            Output(
                "single_tube_coefficient",
                "Coefficient of the top tube alone, or of the vertical surface.",
                "W/(m**2*K)",
                "h_1",
                intermediate=True,
            ),
            Output(
                "effective_latent_heat",
                "Latent heat used, with the subcooling term.",
                "kJ/kg",
                "h'_fg",
                intermediate=True,
            ),
        ),
        formulas=(
            "h = 0.943·[ρ_l·(ρ_l − ρ_v)·g·h_fg·k_l³/(μ_l·(T_sat − T_w)·L)]^(1/4)   (vertical)",
            "h_1 = 0.729·[ρ_l·(ρ_l − ρ_v)·g·h_fg·k_l³/(μ_l·(T_sat − T_w)·d_o)]^(1/4), h = h_1·N^(−1/6)   (horizontal tubes)",
            "h'_fg = h_fg + 0.68·c_p·(T_sat − T_w)",
            "Γ = q·L/h_fg, Re_f = 4·Γ/μ_l   (vertical)",
        ),
        assumptions=(
            "Pure saturated vapour at rest, no non-condensable gas, laminar smooth film, linear temperature "
            "profile across the film.",
            "Condensate properties at the film temperature, about T_w + (T_sat − T_w)/4 to the mean of the two.",
            "The wall temperature is uniform; it depends on the coolant side and usually needs iteration "
            "(mechanical/V-9012).",
        ),
        limitations=(
            "Even a little air or other non-condensable gas lowers the coefficient severely.",
            "Vapour shear (high vapour velocity), condensation inside horizontal tubes, dropwise "
            "condensation and mixtures are not covered.",
            "Low-finned and enhanced tubes are not covered.",
        ),
        sources=(NUSSELT,),
        related=("mechanical/V-9012", "mechanical/V-9008", "mechanical/V-9001", "mechanical/P-123"),
        formula=_formula,
    )
)
