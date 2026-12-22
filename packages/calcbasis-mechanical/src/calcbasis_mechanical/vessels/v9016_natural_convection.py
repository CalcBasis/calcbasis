"""mechanical/V-9016 — natural convection coefficient on plates, a horizontal cylinder and a sphere."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ..piping.p808_fluid_temperature_drop import SPECIFIC_HEAT
from .v9102_tube_side_coefficient import CONDUCTIVITY, VISCOSITY

CALC_ID = "mechanical/V-9016"
G = 9.80665
GEOMETRIES = ("vertical_plate", "horizontal_cylinder", "sphere", "horizontal_plate_up", "horizontal_plate_down")

CHURCHILL_CHU = Source(
    title="Churchill, S. W., and Chu, H. H. S., correlating equations for laminar and turbulent free convection "
    "from a vertical plate and from a horizontal cylinder, International Journal of Heat and Mass Transfer 18 "
    "(1975); Churchill, S. W., free convection around immersed bodies (sphere), Heat Exchanger Design Handbook "
    "(1983)",
    license_status="method_cited",
    note="Vertical plate: Nu = {0.825 + 0.387·Ra^(1/6)/[1 + (0.492/Pr)^(9/16)]^(8/27)}², for all Ra. Horizontal "
    "cylinder: Nu = {0.60 + 0.387·Ra^(1/6)/[1 + (0.559/Pr)^(9/16)]^(8/27)}², Ra up to 10¹². Sphere: Nu = 2 + "
    "0.589·Ra^(1/4)/[1 + (0.469/Pr)^(9/16)]^(4/9)·{1 + 7.44·10⁻⁸·Ra/[1 + (0.469/Pr)^(9/16)]^(16/9)}^(1/12). "
    "The three forms were read on 2026-12-17 in the source code and documentation of the open-source ht "
    "library (Nu_vertical_plate_Churchill, Nu_horizontal_cylinder_Churchill_Chu, Nu_sphere_Churchill), whose "
    "documented examples are reproduced; the ranges were found on 2026-12-22 in public lecture notes (Seoul "
    "National University). The papers were not read.",
    url="https://ht.readthedocs.io/en/release/ht.conv_free_immersed.html",
)
MCADAMS = Source(
    title="McAdams, W. H., Heat Transmission, 3rd edition, McGraw-Hill, 1954: free convection on horizontal plates",
    license_status="method_cited",
    note="Hot surface facing up or cold surface facing down (the buoyant layer can leave the surface): Nu = "
    "0.54·Ra^(1/4) up to Ra = 10⁷ and 0.15·Ra^(1/3) above. Hot surface facing down or cold surface facing up "
    "(the layer is trapped): Nu = 0.27·Ra^(1/4). Characteristic length: surface area divided by perimeter. "
    "Constants as in the open-source ht library (Nu_horizontal_plate_McAdams), read on 2026-12-17; the ranges "
    "(10⁴ to 10¹¹, and 10⁵ to 10¹⁰ for the trapped layer) were found on 2026-12-22 in public lecture notes "
    "(Seoul National University). The book was not read.",
    url="https://ht.readthedocs.io/en/release/ht.conv_free_immersed.html",
)


def nusselt(geometry: str, rayleigh: float, prandtl: float, assisted: bool) -> float:
    """Mean Nusselt number on the characteristic length of the geometry."""
    if geometry == "vertical_plate":
        return (0.825 + 0.387 * rayleigh ** (1 / 6) / (1.0 + (0.492 / prandtl) ** (9 / 16)) ** (8 / 27)) ** 2
    if geometry == "horizontal_cylinder":
        return (0.60 + 0.387 * rayleigh ** (1 / 6) / (1.0 + (0.559 / prandtl) ** (9 / 16)) ** (8 / 27)) ** 2
    if geometry == "sphere":
        psi = 1.0 + (0.469 / prandtl) ** (9 / 16)
        return 2.0 + 0.589 * rayleigh**0.25 / psi ** (4 / 9) * (1.0 + 7.44e-8 * rayleigh / psi ** (16 / 9)) ** (1 / 12)
    if assisted:
        return 0.54 * rayleigh**0.25 if rayleigh <= 1e7 else 0.15 * rayleigh ** (1 / 3)
    return 0.27 * rayleigh**0.25


RANGES = {
    "vertical_plate": (0.0, 1e12),
    "horizontal_cylinder": (1e-5, 1e12),
    "sphere": (0.0, 1e11),
}


def _formula(v, ctx):
    geometry = v["geometry"]
    delta = v["surface_temperature"] - v["fluid_temperature"]
    if delta == 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: surface and fluid have the same temperature, so "
            "nothing drives the flow. No result is returned.",
            hint="Give the surface temperature and the temperature of the fluid far from the surface.",
        )
    length = v["characteristic_length"] / 1e3
    mu = v["dynamic_viscosity"] * 1e-3
    rho, k = v["density"], v["thermal_conductivity"]
    nu = mu / rho
    prandtl = v["specific_heat"] * mu / k
    grashof = G * v["expansion_coefficient"] * abs(delta) * length**3 / (nu * nu)
    rayleigh = grashof * prandtl
    assisted = (geometry == "horizontal_plate_up") == (delta > 0.0)
    number = nusselt(geometry, rayleigh, prandtl, assisted)
    h = number * k / length
    if geometry.startswith("horizontal_plate"):
        low, high = (1e4, 1e11) if assisted else (1e5, 1e10)
        if not assisted:
            ctx.warn(
                "trapped_layer",
                "The warm layer lies under the surface (or the cold layer on top of it) and cannot leave: the "
                "coefficient is about half that of the opposite side.",
            )
    else:
        low, high = RANGES[geometry]
    if not low <= rayleigh <= high:
        ctx.warn(
            "rayleigh_outside_range",
            f"Ra = {rayleigh:.3g} is outside the range of the correlation ({low:g} to {high:g}); the result is "
            "an extrapolation.",
        )
    if geometry == "sphere" and prandtl < 0.5:
        ctx.warn("prandtl_outside_range", f"Pr = {prandtl:.3g}: the sphere relation is stated for Pr of 0.5 and more.")
    return {
        "heat_transfer_coefficient": h,
        "heat_flux": h * abs(delta),
        "nusselt_number": number,
        "rayleigh_number": rayleigh,
        "grashof_number": grashof,
        "prandtl_number": prandtl,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Natural convection coefficient (vertical and horizontal plates, horizontal cylinder, sphere)",
        version="1.0.0",
        summary=(
            "Mean heat transfer coefficient by natural convection on a vertical plate or wall, a horizontal "
            "cylinder, a sphere, or a horizontal plate facing up or down, from the temperature difference and "
            "the fluid properties: Churchill-Chu, Churchill and McAdams correlations."
        ),
        keywords=(
            "natural convection",
            "free convection",
            "Churchill-Chu",
            "Rayleigh number",
            "Grashof number",
            "vertical plate",
            "horizontal cylinder",
            "tank wall heat loss",
            "自然对流",
            "自然对流换热系数",
            "瑞利数",
            "格拉晓夫数",
            "竖壁",
            "水平圆柱",
        ),
        inputs=(
            Param(
                "geometry",
                "vertical_plate (also the wall of a vertical vessel), horizontal_cylinder, sphere, "
                "horizontal_plate_up (the surface faces up) or horizontal_plate_down (it faces down).",
                kind="choice",
                choices=GEOMETRIES,
            ),
            Param(
                "characteristic_length",
                "Height of the vertical plate, diameter of the cylinder or sphere, or area divided by perimeter "
                "of the horizontal plate.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("surface_temperature", "Temperature of the surface.", unit="degC", symbol="T_s", hard_min=-273.15),
            Param(
                "fluid_temperature",
                "Temperature of the fluid far from the surface.",
                unit="degC",
                symbol="T_f",
                hard_min=-273.15,
            ),
            Param(
                "density",
                "Density of the fluid at the film temperature, the mean of surface and fluid temperature.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            VISCOSITY,
            SPECIFIC_HEAT,
            CONDUCTIVITY,
            Param(
                "expansion_coefficient",
                "Volumetric thermal expansion coefficient of the fluid at the film temperature. For a gas it is "
                "1 over the absolute film temperature; water at 20 °C has about 0.00021 1/K. No default.",
                unit="1/K",
                symbol="β",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("heat_transfer_coefficient", "Mean natural convection coefficient.", "W/(m**2*K)", "h"),
            Output("heat_flux", "Convective heat flux, h·|T_s − T_f|.", "W/m**2", "q"),
            Output("nusselt_number", "Mean Nusselt number on the characteristic length.", "1", "Nu"),
            Output("rayleigh_number", "Gr·Pr.", "1", "Ra"),
            Output("grashof_number", "g·β·|T_s − T_f|·L³/ν².", "1", "Gr", intermediate=True),
            Output("prandtl_number", "Prandtl number of the fluid.", "1", "Pr", intermediate=True),
        ),
        formulas=(
            "Ra = Gr·Pr, Gr = g·β·|T_s − T_f|·L³/ν², ν = μ/ρ, Pr = c_p·μ/k",
            "Nu = {0.825 + 0.387·Ra^(1/6)/[1 + (0.492/Pr)^(9/16)]^(8/27)}²   (vertical plate)",
            "Nu = {0.60 + 0.387·Ra^(1/6)/[1 + (0.559/Pr)^(9/16)]^(8/27)}²   (horizontal cylinder)",
            "Nu = 2 + 0.589·Ra^(1/4)/ψ^(4/9)·[1 + 7.44·10⁻⁸·Ra/ψ^(16/9)]^(1/12), ψ = 1 + (0.469/Pr)^(9/16)   (sphere)",
            "Nu = 0.54·Ra^(1/4) (Ra ≤ 10⁷) or 0.15·Ra^(1/3)   (horizontal plate, layer free to leave); "
            "Nu = 0.27·Ra^(1/4)   (layer trapped)",
            "h = Nu·k/L",
        ),
        assumptions=(
            "Isothermal surface in a large body of still fluid; fluid properties at the film temperature.",
            "Mean coefficient over the whole surface; laminar and turbulent ranges are covered by the same "
            "relation for the vertical plate, the cylinder and the sphere.",
        ),
        limitations=(
            "No radiation: in air at moderate temperature radiation is of the same size as natural convection "
            "and must be added (mechanical/V-9017).",
            "No enclosed gaps, inclined plates, tube bundles or forced draught; a vertical cylinder is treated "
            "as a vertical plate only when its diameter is large against the boundary layer thickness.",
        ),
        sources=(CHURCHILL_CHU, MCADAMS),
        related=("mechanical/V-9017", "mechanical/P-801", "mechanical/V-9008"),
        formula=_formula,
    )
)
