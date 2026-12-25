"""Complete combustion of gaseous, liquid and solid fuels with dry air, and the heat its flue gas carries."""

from __future__ import annotations

import math

from calcbasis import CalcError, Param, Source

from ._common import own, positive, scope_error, temperature

GAS = 8.314510  # J/(mol·K), the value of the source
REFERENCE = 298.15
T_MAX = 1700.0  # °C, above which carbon dioxide and water vapour split up
NASA_GAS = Source(
    title="NASA Glenn Coefficients for Calculating Thermodynamic Properties of Individual Species",
    publisher="B. J. McBride, M. J. Zehe and S. Gordon, NASA/TP-2002-211556",
    year=2002,
    license_status="public_domain",
    section="Equations 1 and 2, table B1 and appendix D",
    url="https://ntrs.nasa.gov/citations/20020085330",
    note="Read for the heat capacities and enthalpies of nitrogen, oxygen, argon, carbon dioxide, water vapour and "
    "sulfur dioxide from 200 to 6000 K, the heats of formation of the fuel gases and the composition of dry air.",
)
DOE_HEATING = Source(
    title="Improving Process Heating System Performance: A Sourcebook for Industry, 3rd edition",
    publisher="U.S. Department of Energy, Advanced Manufacturing Office, and Industrial Heating Equipment Association",
    year=2015,
    license_status="public_domain",
    section="Appendix B, process heating tip sheets 1, 2, 5, 7 and 8",
    url="https://www.energy.gov/sites/prod/files/2016/04/f30/Improving%20Process%20Heating%20System%20Performance"
    "%20A%20Sourcebook%20for%20Industry%20Third%20Edition_0.pdf",
    note="Read for the notion of available heat, the saving by preheated air and by less excess air, the loss "
    "through openings and by cold air; its examples are compared in the verification cases.",
)
STOICHIOMETRY = own(
    "Complete combustion",
    "Derived from the balance of atoms and energy: all carbon, hydrogen and sulfur burn, and nothing splits up.",
)

# a1 to a7 and b1 of Cp/R and H/(R·T), below and above 1000 K
_COEFFICIENTS = {
    "N2": (
        (2.210371497e4, -3.818461820e2, 6.082738360, -8.530914410e-3, 1.384646189e-5, -9.625793620e-9)
        + (2.519705809e-12, 7.108460860e2),
        (5.877124060e5, -2.239249073e3, 6.066949220, -6.139685500e-4, 1.491806679e-7, -1.923105485e-11)
        + (1.061954386e-15, 1.283210415e4),
    ),
    "O2": (
        (-3.425563420e4, 4.847000970e2, 1.119010961, 4.293889240e-3, -6.836300520e-7, -2.023372700e-9)
        + (1.039040018e-12, -3.391454870e3),
        (-1.037939022e6, 2.344830282e3, 1.819732036, 1.267847582e-3, -2.188067988e-7, 2.053719572e-11)
        + (-8.193467050e-16, -1.689010929e4),
    ),
    "CO2": (
        (4.943650540e4, -6.264116010e2, 5.301725240, 2.503813816e-3, -2.127308728e-7, -7.689988780e-10)
        + (2.849677801e-13, -4.528198460e4),
        (1.176962419e5, -1.788791477e3, 8.291523190, -9.223156780e-5, 4.863676880e-9, -1.891053312e-12)
        + (6.330036590e-16, -3.908350590e4),
    ),
    "H2O": (
        (-3.947960830e4, 5.755731020e2, 9.317826530e-1, 7.222712860e-3, -7.342557370e-6, 4.955043490e-9)
        + (-1.336933246e-12, -3.303974310e4),
        (1.034972096e6, -2.412698562e3, 4.646110780, 2.291998307e-3, -6.836830480e-7, 9.426468930e-11)
        + (-4.822380530e-15, -1.384286509e4),
    ),
    "SO2": (
        (-5.310842140e4, 9.090311670e2, -2.356891244, 2.204449885e-2, -2.510781471e-5, 1.446300484e-8)
        + (-3.369070940e-12, -4.113752080e4),
        (-1.127640116e5, -8.252261380e2, 7.616178630, -1.999327610e-4, 5.655631430e-8, -5.454316610e-12)
        + (2.918294102e-16, -3.351308690e4),
    ),
}
MOLAR = {"N2": 28.0134, "O2": 31.9988, "CO2": 44.0095, "H2O": 18.01528, "SO2": 64.0638, "Ar": 39.948}
AIR = {"N2": 0.78084, "O2": 0.209476, "Ar": 0.009365, "CO2": 0.000319}
AIR_MOLAR = sum(x * MOLAR[k] for k, x in AIR.items())
FORMATION = {"CO2": -393510.0, "H2O": -241826.0, "SO2": -296810.0}
CONDENSATION = 285830.0 - 241826.0  # J/mol of water at 25 °C
CARBON, HYDROGEN, OXYGEN, NITROGEN, SULFUR = 12.0107, 1.00794, 15.9994, 14.0067, 32.065
# C, H, O, N atoms and heat of formation in J/mol
FUELS = {
    "methane": (1, 4, 0, 0, -74600.0),
    "ethane": (2, 6, 0, 0, -83852.0),
    "propane": (3, 8, 0, 0, -104680.0),
    "butane": (4, 10, 0, 0, -125790.0),
    "hydrogen": (0, 2, 0, 0, 0.0),
    "carbon_monoxide": (1, 0, 1, 0, -110535.0),
    "carbon_dioxide": (1, 0, 2, 0, -393510.0),
    "nitrogen": (0, 0, 0, 2, 0.0),
}
_PURE = ("methane", "propane", "butane", "hydrogen", "carbon_monoxide")
_SOLID = ("carbon_mass", "hydrogen_mass", "oxygen_mass", "nitrogen_mass", "sulfur_mass", "water_mass")


def _share(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="1", symbol=symbol, hard_min=0.0, hard_max=1.0, required=False)


FUEL = (
    Param(
        "fuel",
        "A pure gas; gas_mixture with its shares by volume; or by_mass for oil, coal and wood with their analysis.",
        kind="choice",
        choices=(*_PURE, "gas_mixture", "by_mass"),
    ),
    _share("methane", "Methane in the gas mixture, by volume.", "x_CH4"),
    _share("ethane", "Ethane in the gas mixture.", "x_C2H6"),
    _share("propane", "Propane in the gas mixture.", "x_C3H8"),
    _share("butane", "Butane in the gas mixture.", "x_C4H10"),
    _share("hydrogen", "Hydrogen in the gas mixture.", "x_H2"),
    _share("carbon_monoxide", "Carbon monoxide in the gas mixture.", "x_CO"),
    _share("carbon_dioxide", "Carbon dioxide in the gas mixture.", "x_CO2"),
    _share("nitrogen", "Nitrogen in the gas mixture.", "x_N2"),
    _share("carbon_mass", "Carbon in the fuel by mass, as fired.", "w_C"),
    _share("hydrogen_mass", "Hydrogen in the fuel by mass, without that of its water.", "w_H"),
    _share("oxygen_mass", "Oxygen in the fuel by mass, without that of its water.", "w_O"),
    _share("nitrogen_mass", "Nitrogen in the fuel by mass.", "w_N"),
    _share("sulfur_mass", "Sulfur in the fuel by mass.", "w_S"),
    _share("water_mass", "Water in the fuel by mass.", "w_W"),
    positive(
        "lower_heating_value", "Lower heating value of a fuel given by mass, as fired.", "MJ/kg", "H_u", required=False
    ),
)


def excess(name: str = "excess_air", symbol: str = "e", text: str = "Excess air over that needed", **kwargs) -> Param:
    return Param(name, f"{text}, as a share.", unit="1", symbol=symbol, hard_min=0.0, hard_max=10.0, **kwargs)


OXYGEN_READING = Param(
    "flue_oxygen",
    "Oxygen in the dry flue gas by volume, in place of excess_air.",
    unit="1",
    symbol="x_O2",
    hard_min=0.0,
    hard_max=0.2,
    required=False,
)
AIR_IN = temperature(
    "air_temperature", "Temperature of the combustion air.", "t_c", default=25.0, default_reason="air not preheated"
)


def enthalpy(species: str, celsius: float) -> float:
    """Heat to warm a mole from 25 °C, in J."""
    if species == "Ar":
        return 2.5 * GAS * (celsius + 273.15 - REFERENCE)

    def absolute(t):
        a = _COEFFICIENTS[species][t > 1000.0]
        rest = sum(a[i] * t ** (i - 2) / (i - 1) for i in range(2, 7))
        return GAS * t * (-a[0] / t**2 + a[1] * math.log(t) / t + rest + a[7] / t)

    return absolute(celsius + 273.15) - absolute(REFERENCE)


def heat_of(gas: dict[str, float], celsius: float) -> float:
    """Heat in J to warm these moles from 25 °C, all water staying vapour."""
    return sum(n * enthalpy(k, celsius) for k, n in gas.items() if n)


def mass_of(gas: dict[str, float]) -> float:
    """Mass in kg of these moles."""
    return sum(n * MOLAR[k] for k, n in gas.items()) / 1000.0


def air_heat(celsius: float) -> float:
    """Heat to warm dry air from 25 °C, in J/kg."""
    return heat_of(AIR, celsius) / (AIR_MOLAR / 1000.0)


def need_warm(calc_id: str, name: str, t: float, low: float = -60.0, high: float = T_MAX) -> None:
    if not low <= t <= high:
        raise scope_error(
            calc_id,
            f"{name} is {t:.4g} °C, outside {low:g} to {high:g} °C.",
            "Above 1700 °C carbon dioxide and water vapour split up, which is not covered.",
        )


class Combustion:
    """One mole of gas, or one kilogram of a fuel given by mass, burnt completely with dry air."""

    def __init__(self, calc_id: str, v):
        self.calc_id = calc_id
        kind = v["fuel"]
        gases = [k for k in FUELS if v[k] is not None]
        solids = [k for k in (*_SOLID, "lower_heating_value") if v[k] is not None]
        if (gases and kind != "gas_mixture") or (solids and kind != "by_mass"):
            raise CalcError(
                "invalid_value",
                f"{calc_id}: {', '.join(gases + solids)} do not belong to fuel {kind}.",
                hint="Shares by volume belong to gas_mixture, shares by mass and lower_heating_value to by_mass.",
            )
        if kind == "by_mass":
            self._by_mass(v)
        else:
            self._gas({kind: 1.0} if kind != "gas_mixture" else {k: v[k] for k in gases})
        if self.oxygen <= 0.0 or self.lower <= 0.0:
            raise scope_error(calc_id, "the fuel gives no heat.", "Check its composition.")
        self.higher = self.lower + CONDENSATION * self.products["H2O"]

    def _gas(self, shares):
        total = sum(shares.values())
        if abs(total - 1.0) > 0.005:
            raise scope_error(self.calc_id, f"the shares of the gas add up to {total:.4g}, not 1.", "Check them.")
        c, h, o, n, formation = (sum(x / total * FUELS[k][i] for k, x in shares.items()) for i in range(5))
        self.products = {"CO2": c, "H2O": h / 2.0, "SO2": 0.0, "N2": n / 2.0}
        self.oxygen = c + h / 4.0 - o / 2.0
        self.lower = formation - c * FORMATION["CO2"] - h / 2.0 * FORMATION["H2O"]
        self.mass = (c * CARBON + h * HYDROGEN + o * OXYGEN + n * NITROGEN) / 1000.0

    def _by_mass(self, v):
        if v["carbon_mass"] is None or v["hydrogen_mass"] is None or v["lower_heating_value"] is None:
            raise CalcError(
                "missing_input",
                f"{self.calc_id}: by_mass needs carbon_mass, hydrogen_mass and lower_heating_value.",
                hint="Take them from the analysis of the fuel.",
            )
        w = {k: v[k] or 0.0 for k in _SOLID}
        if sum(w.values()) > 1.0 + 1e-9:
            raise scope_error(self.calc_id, "the shares by mass add up to more than 1.", "The rest is ash.")
        c, h = 1000.0 * w["carbon_mass"] / CARBON, 1000.0 * w["hydrogen_mass"] / HYDROGEN
        s, n = 1000.0 * w["sulfur_mass"] / SULFUR, 1000.0 * w["nitrogen_mass"] / NITROGEN
        water = 1000.0 * w["water_mass"] / MOLAR["H2O"]
        self.products = {"CO2": c, "H2O": h / 2.0 + water, "SO2": s, "N2": n / 2.0}
        self.oxygen = c + h / 4.0 + s - 1000.0 * w["oxygen_mass"] / OXYGEN / 2.0
        self.lower, self.mass = v["lower_heating_value"] * 1e6, 1.0

    def air(self, excess_air: float) -> float:
        """Moles of dry air."""
        return (1.0 + excess_air) * self.oxygen / AIR["O2"]

    def flue(self, excess_air: float) -> dict[str, float]:
        """Moles of each gas in the flue."""
        air = self.air(excess_air)
        gas = {k: n + air * AIR.get(k, 0.0) for k, n in self.products.items()}
        return gas | {"O2": excess_air * self.oxygen, "Ar": air * AIR["Ar"]}

    def dry_oxygen(self, excess_air: float) -> float:
        gas = self.flue(excess_air)
        return gas["O2"] / (sum(gas.values()) - gas["H2O"])

    def excess_from(self, v, prefix: str = "") -> float:
        """Excess air as given, or from the oxygen in the dry flue gas."""
        given, reading = v[f"{prefix}excess_air"], v[f"{prefix}flue_oxygen"]
        if (given is None) == (reading is None):
            raise CalcError(
                "missing_input", f"{self.calc_id}: give excess_air or flue_oxygen.", hint="Give one of the two."
            )
        if given is not None:
            return given
        # x = e·n/(d + e·a): d dry gas without excess, a air per unit of excess
        gas = self.flue(0.0)
        dry = sum(gas.values()) - gas["H2O"]
        found = reading * dry / (self.oxygen - reading * self.air(0.0))
        if not 0.0 <= found <= 10.0:
            raise scope_error(self.calc_id, "this much oxygen needs more than ten times the air.", "Check it.")
        return found

    def available(self, excess_air: float, flue: float, air: float) -> float:
        """Heat in J left in the furnace per unit of fuel: H_u + heat of the air − heat of the flue gas."""
        return self.lower + self.air(excess_air) * heat_of(AIR, air) - heat_of(self.flue(excess_air), flue)
