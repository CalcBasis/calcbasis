"""mechanical/H-2302 — properties of phase change materials."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._common import positive

CALC_ID = "mechanical/H-2302"


NASA_PCM = Source(
    title="NASA CR-61363, Phase change materials handbook",
    publisher="D. V. Hale, M. J. Hoover and M. J. O'Neill, Lockheed Missiles and Space Company, for NASA",
    year=1971,
    license_status="public_domain",
    section="Tables 5-8 to 5-13, 5-15, 5-18, 5-22, 5-23 and 5-25 to 5-27",
    url="https://ntrs.nasa.gov/api/citations/19720012306/downloads/19720012306.pdf",
    note="The values are read from the pages in SI units. For the liquid of sodium phosphate dodecahydrate the handbook "
    "prints 476 W/(m·K), a slip by a factor of 1000: a salt melt lies near 0.5 W/(m·K), as its solid does.",
)
# melting point °C, latent heat kJ/kg, densities, specific heats and conductivities of solid and liquid
_TABLE = {
    "n_tetradecane": (5.5, 226.0, 825.0, 771.0, 2070.0, None, 0.15, None),
    "n_hexadecane": (16.7, 237.1, 835.0, 776.0, 2110.0, None, 0.15, None),
    "n_octadecane": (28.0, 243.0, 814.0, 774.0, 2160.0, None, 0.15, None),
    "n_eicosane": (36.7, 247.0, 856.0, 778.0, 2210.0, 2010.0, 0.15, None),
    "polyethylene_glycol_600": (22.5, 146.0, None, 1100.0, 2250.0, None, 0.16, None),
    "acetic_acid": (16.7, 187.0, None, 1050.0, 2040.0, 1960.0, None, 0.18),
    "myristic_acid": (58.0, 199.0, None, 858.0, 1590.0, 2260.0, None, None),
    "acetamide": (81.0, 241.0, 1159.0, 998.6, None, None, None, None),
    "sodium_phosphate_dodecahydrate": (36.0, 280.0, 1520.0, None, 1690.0, 1940.0, 0.514, 0.476),
    "lithium_nitrate_trihydrate": (29.88, 296.0, 1550.0, 1430.0, None, None, None, None),
    "cerrobend": (70.0, 32.6, 9400.0, None, 167.0, 167.0, 19.0, None),
    "gallium": (29.78, 80.3, 5903.0, 6093.0, 340.0, 397.0, 33.7, None),
    "water": (0.0, 333.4, 916.8, 999.8, 2040.0, 4210.0, 2.2, 0.567),
}
SUPERCOOLS = {"lithium_nitrate_trihydrate"}


def _formula(v, ctx):
    melt, latent, solid, liquid, heat_solid, heat_liquid, guide, guide_liquid = _TABLE[v["material"]]
    density = min(x for x in (solid, liquid) if x is not None)
    found = {
        "melting_temperature": melt,
        "latent_heat": latent,
        "density_solid": solid,
        "density_liquid": liquid,
        "specific_heat_solid": heat_solid,
        "specific_heat_liquid": heat_liquid,
        "conductivity": guide,
        "conductivity_liquid": guide_liquid,
        "volume_change": solid / liquid - 1.0 if solid and liquid else None,
        "latent_heat_volume": latent * density / 1000.0,
    }
    if v["heat"] is not None:
        found["mass_needed"] = v["heat"] / latent
        found["volume_needed"] = 1000.0 * v["heat"] / latent / density
    if v["material"] in SUPERCOOLS:
        ctx.warn("supercooling", "Without a catalyst it may have to be cooled 30 K below its melting point to freeze.")
    return {name: value for name, value in found.items() if value is not None}


register(
    Calculation(
        id=CALC_ID,
        name="Phase change material: melting point, latent heat and other data",
        version="1.0.0",
        summary=(
            "Melting point, latent heat, densities, specific heats and conductivity of paraffins, organic acids, "
            "salt hydrates, metals and ice from a NASA handbook, with the mass and volume that hold a given heat."
        ),
        keywords=(
            "phase change material properties",
            "PCM melting point",
            "latent heat of paraffin",
            "octadecane properties",
            "eicosane latent heat",
            "salt hydrate latent heat",
            "相变材料物性",
            "石蜡熔点 潜热",
            "十八烷",
            "二十烷",
            "水合盐 相变潜热",
            "相变材料导热系数",
        ),
        inputs=(
            Param("material", "Material.", kind="choice", choices=tuple(_TABLE)),
            positive("heat", "Heat to be held by melting.", "kJ", "Q", required=False),
        ),
        outputs=(
            Output("melting_temperature", "Melting point.", "degC", "t_m"),
            Output("latent_heat", "Latent heat of melting.", "kJ/kg", "r"),
            Output("density_solid", "Density of the solid.", "kg/m**3", "ρ_s"),
            Output("density_liquid", "Density of the liquid.", "kg/m**3", "ρ_l"),
            Output("specific_heat_solid", "Specific heat of the solid.", "J/(kg*K)", "c_s"),
            Output("specific_heat_liquid", "Specific heat of the liquid.", "J/(kg*K)", "c_l"),
            Output(
                "conductivity",
                "Thermal conductivity near the melting point; of the solid where the handbook tells them apart.",
                "W/(m*K)",
                "k",
            ),
            Output("conductivity_liquid", "Thermal conductivity of the liquid.", "W/(m*K)", "k_l"),
            Output("volume_change", "Growth in volume on melting.", "1", "Δv"),
            Output("latent_heat_volume", "Latent heat per volume at the lower density.", "MJ/m**3", "r_V"),
            Output("mass_needed", "Mass that holds the heat by melting.", "kg", "m"),
            Output("volume_needed", "Volume of that mass at the lower density.", "L", "V"),
        ),
        formulas=(
            "Δv = ρ_s/ρ_l − 1",
            "r_V = r·ρ, ρ the lower of ρ_s and ρ_l",
            "m = Q/r, V = m/ρ",
        ),
        assumptions=("The values belong to pure materials close to the melting point.",),
        limitations=(
            "A value that the handbook does not give is left out.",
            (
                "Many salt hydrates and some metals have to be cooled below the melting point before they freeze: the "
                "handbook gives up to 30 K for lithium nitrate trihydrate."
            ),
            (
                "Commercial paraffins are mixtures that melt over a range and hold less heat: use the data sheet for "
                "the design."
            ),
            "Polyethylene glycol 600 melts from 20 to 25 °C; the middle is given.",
        ),
        sources=(NASA_PCM,),
        related=(
            "mechanical/H-2301",
            "mechanical/H-2303",
            "mechanical/H-9202",
        ),
        formula=_formula,
    )
)
