"""mechanical/V-9009 — typical fouling resistances of common fluids (Coulson and Richardson)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-9009"

SOURCE = Source(
    title="Coulson and Richardson's Chemical Engineering, Volume 6 (Sinnott), chapter 12, table of typical fouling "
    "factors (coefficients)",
    license_status="method_cited",
    note="Typical fouling coefficients in W/(m²·K) for nineteen fluids, restated in this project's own table. "
    "The book was not read: the values were taken from the reproduction of the table in a public NPTEL course "
    "(Process Design of Heat Exchangers, module 1, lecture 2), which gives both the coefficient and the "
    "resistance; the two columns were checked against each other as reciprocals, and the one entry that does "
    "not match (oil-free steam, printed as 0.0025) is taken from the coefficient, 1/4000 = 0.00025 m²·K/W. The printed resistance column is rounded (0.0003 for 3000 W/(m²·K), 0.0001 for "
    "12 000); here the resistance is the exact reciprocal of the coefficient. "
    "These are typical ranges, not the TEMA RGP-T-2.4 table, which was not found in a readable public source.",
)

# fluid -> (lower, upper) fouling coefficient in W/(m2 K); the resistance is the reciprocal
COEFFICIENTS = {
    "river_water": (3000.0, 12000.0),
    "sea_water": (1000.0, 3000.0),
    "cooling_tower_water": (3000.0, 6000.0),
    "towns_water_soft": (3000.0, 5000.0),
    "towns_water_hard": (1000.0, 2000.0),
    "steam_condensate": (1500.0, 5000.0),
    "steam_oil_free": (4000.0, 10000.0),
    "steam_oil_traces": (2000.0, 5000.0),
    "refrigerated_brine": (3000.0, 5000.0),
    "air_industrial_gases": (5000.0, 10000.0),
    "flue_gases": (2000.0, 5000.0),
    "organic_vapours": (5000.0, 5000.0),
    "organic_liquids": (5000.0, 5000.0),
    "light_hydrocarbons": (5000.0, 5000.0),
    "heavy_hydrocarbons": (2000.0, 2000.0),
    "boiling_organics": (2500.0, 2500.0),
    "condensing_organics": (5000.0, 5000.0),
    "heat_transfer_fluids": (5000.0, 5000.0),
    "aqueous_salt_solutions": (3000.0, 5000.0),
}


def _formula(v, ctx):
    low, high = COEFFICIENTS[v["fluid"]]
    return {
        "fouling_resistance": 1.0 / low,
        "fouling_resistance_clean": 1.0 / high,
        "fouling_coefficient": low,
        "fouling_coefficient_clean": high,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Typical fouling resistances of common fluids",
        version="1.0.0",
        summary=(
            "Typical fouling resistance and fouling coefficient of a fluid for heat exchanger design, as the "
            "range given in Coulson and Richardson for nineteen common fluids."
        ),
        keywords=(
            "fouling factor",
            "fouling resistance",
            "dirt factor",
            "cooling water fouling",
            "typical fouling coefficients",
            "污垢热阻",
            "污垢系数",
            "结垢热阻",
            "冷却水污垢",
        ),
        inputs=(Param("fluid", "Fluid.", kind="choice", choices=tuple(COEFFICIENTS)),),
        outputs=(
            Output(
                "fouling_resistance",
                "Fouling resistance at the dirty end of the typical range (the value to design with).",
                "m**2*K/W",
                "R_f",
            ),
            Output(
                "fouling_resistance_clean", "Fouling resistance at the clean end of the range.", "m**2*K/W", "R_f,min"
            ),
            Output(
                "fouling_coefficient",
                "Fouling coefficient at the dirty end of the range.",
                "W/(m**2*K)",
                "h_f",
                intermediate=True,
            ),
            Output(
                "fouling_coefficient_clean",
                "Fouling coefficient at the clean end of the range.",
                "W/(m**2*K)",
                "h_f,max",
                intermediate=True,
            ),
        ),
        formulas=("R_f = 1/h_f",),
        assumptions=("The fluid and service are ordinary; the table gives typical values for preliminary design.",),
        limitations=(
            "Fouling depends on velocity, temperature, water treatment and time; plant experience or the "
            "client's specification takes precedence.",
            "This is not the TEMA table of fouling resistances.",
        ),
        sources=(SOURCE,),
        related=("mechanical/V-9008", "mechanical/V-9011", "mechanical/V-9013", "mechanical/V-9001"),
        formula=_formula,
    )
)
