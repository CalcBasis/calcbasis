"""Shared parts of the reactors for waste gas and water, after the manuals of the US EPA.

The manuals work in US units. The relations here keep the printed constants and convert at the edge.
"""

from __future__ import annotations

from calcbasis import Param, Source

from ._common import nonnegative, positive

FOOT = 0.3048  # m
CFM = FOOT**3 * 60.0  # m³/h per ft³/min
MMBTU = 0.29307107  # MW per MMBtu/h
LB_MMBTU = 453.59237 / 1055.05585 * 1000.0  # mg/MJ per lb/MMBtu
GALLON = 3.785411784  # L
M_NO2 = 46.01
MOLAR_MASS = {"ammonia": 17.03, "urea": 60.06}  # as printed
DENSITY = {"ammonia": 56.0 * 16.01846337, "urea": 71.0 * 16.01846337}  # 29 % ammonia, 50 % urea, at 60 °F
STRENGTH = {"ammonia": 0.29, "urea": 0.50}


def _epa(title: str, section: str, url: str, note: str) -> Source:
    return Source(
        title=title,
        publisher="US Environmental Protection Agency",
        license_status="public_domain",
        section=section,
        url=url,
        note=note,
    )


_COST = "EPA Air Pollution Control Cost Manual, "
SCR_MANUAL = _epa(
    _COST + "7th edition, Selective Catalytic Reduction (2016, revised 2017)",
    "2.3.7 to 2.3.13 and 2.5.1",
    "https://www.epa.gov/sites/default/files/2017-12/documents/scrcostmanualchapter7thedition_2016revisions2017.pdf",
    "Equations 2.13 to 2.38. The numbers of design example 1 are used as verification cases.",
)
SNCR_MANUAL = _epa(
    _COST + "7th edition, Selective Noncatalytic Reduction (2016, revised 2017)",
    "1.3.1 and 1.5.1",
    "https://www.epa.gov/sites/production/files/2017-12/documents/sncrcostmanualchapter7thedition20162017revisions.pdf",
    "Equations 1.13 to 1.21. The numbers of the design example are used as verification cases.",
)
INCINERATOR_MANUAL = _epa(
    _COST + "6th edition, section 3.2, chapter 2, Incinerators",
    "2.4, steps 2 to 11",
    "https://www.epa.gov/sites/production/files/2020-07/documents/cs3-2ch2.pdf",
    "Equations 2.14 to 2.28. An older edition of the chapter; the balances do not depend on it. The numbers of the "
    "example are used as verification cases.",
)
DISINFECTION_MANUAL = _epa(
    "Disinfection Profiling and Benchmarking, Technical Guidance Manual (EPA 815-R-20-003)",
    "4.2 to 4.6, 5.4 and example H-3",
    "https://www.epa.gov/system/files/documents/2022-02/disprof_bench_3rules_final_508.pdf",
    "Equations 4-1 to 4-3 and 5-1, table 4-2 and the regression of Smith et al. (1995) printed in example H-3. The "
    "numbers of the examples are used as verification cases.",
)

BURNER = (
    positive("heat_input", "Highest heat input of the boiler or furnace, gross heating value.", "MW", "Q_B"),
    positive(
        "nox_in", "NOx in the gas before the treatment, as NO2 per heat input (1 lb/MMBtu = 430).", "mg/MJ", "x_N"
    ),
)
SOLUTION = (
    Param(
        "reagent",
        "Reagent that is injected.",
        kind="choice",
        choices=("ammonia", "urea"),
        default="ammonia",
        default_reason="the usual reagent of catalytic plants",
    ),
    Param(
        "strength",
        "Mass fraction of the reagent in the stored solution.",
        unit="1",
        symbol="w_s",
        hard_min=0.0,
        hard_min_exclusive=True,
        hard_max=1.0,
        required=False,
        default_reason="29 % ammonia or 50 % urea",
    ),
    positive(
        "solution_density",
        "Density of the stored solution.",
        "kg/m**3",
        "ρ_s",
        required=False,
        default_reason="897 for 29 % ammonia, 1137 for 50 % urea, at 16 °C; needed for other strengths",
    ),
    nonnegative(
        "storage_time",
        "Days of full load that the tank has to last.",
        "day",
        "t_s",
        required=False,
        default=14.0,
        default_reason="a common requirement in the manual",
    ),
)
SOLUTION_FORMULA = (
    "m_s = m_r/w_s, V_s = m_s/ρ_s, V_t = 24·V_s·t_s",
    r"m_s = \frac{m_r}{w_s}, \quad V_s = \frac{m_s}{\rho_s}, \quad V_t = 24 \, V_s t_s",
)


def solution(v, mass: float) -> dict[str, float]:
    """Stored solution for a reagent flow in kg/h."""
    kind = v["reagent"]
    strength = v["strength"] or STRENGTH[kind]
    density = v["solution_density"] or DENSITY[kind]
    volume = 1000.0 * mass / strength / density
    return {
        "reagent_flow": mass,
        "solution_flow": mass / strength,
        "solution_volume": volume,
        "tank_volume": 24.0 * volume * v["storage_time"] / 1000.0,
    }


def needs_density(v) -> bool:
    """True if a strength is given that the printed density does not belong to."""
    return v["strength"] is not None and v["solution_density"] is None and v["strength"] != STRENGTH[v["reagent"]]


class Burner:
    """Heat balance of an incinerator with a recuperator, equation 2.21 of the manual, per kg of waste gas.

    Temperatures in °C, heats in kJ/kg. The losses are a share of the sensible heat of the outlet gas.
    """

    def __init__(self, v, outlet: float):
        self.cp, self.fuel_heat = v["specific_heat"], v["fuel_heat"]
        self.reference, self.loss = v["fuel_temperature"], 1.0 + v["loss"]
        self.preheat = v["gas_temperature"] + v["recovery"] * (outlet - v["gas_temperature"])
        self.exhaust = outlet - (self.preheat - v["gas_temperature"])
        self.outlet = outlet

    def fuel(self, heat: float) -> float:
        """Fuel per kg of waste gas; negative if the waste gas releases more than needed."""
        rise = self.loss * self.cp * (self.outlet - self.reference)
        return (rise - self.cp * (self.preheat - self.reference) - heat) / (self.fuel_heat - rise)

    def after_burner(self, fuel: float) -> float:
        """Temperature before the catalyst, where only the fuel has burnt."""
        sensible = self.cp * (self.preheat - self.reference) + fuel * self.fuel_heat
        return self.reference + sensible / (self.loss * self.cp * (1.0 + fuel))


UV_MANUAL = _epa(
    "Ultraviolet Disinfection Guidance Manual for the Final LT2ESWTR (EPA 815-R-06-007)",
    "5.9 and examples of chapter 5",
    "https://www.epa.gov/system/files/documents/2022-10/ultraviolet-disinfection-guidance-manual-2006.pdf",
    "Read for the validation factor and its parts and for the table of the t values. The numbers of the examples are "
    "used as verification cases.",
)
IUPAC_FIGURES = Source(
    title="Figures-of-merit for the technical development and application of advanced oxidation technologies for both "
    "electric- and solar-driven systems, Pure and Applied Chemistry 73 (2001) no. 4, pages 627 to 637",
    publisher="J. R. Bolton, K. G. Bircher, W. Tumas and C. A. Tolman, IUPAC",
    license_status="method_cited",
    url="https://stats.iupac.org/publications/pac/2001/pdf/7304x0627.pdf",
    note="Read as extracted text for the electric energy per mass and per order. The numbers of the examples are used as "
    "verification cases.",
)
