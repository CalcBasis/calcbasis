"""mechanical/H-9008 — boil-off and hold time of a cryogenic vessel."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import own, positive, scope_error

CALC_ID = "mechanical/H-9008"


HOLD = own(
    "Balance of mass and energy of a vessel with liquid and vapour",
    "Derived from the first law for a rigid vessel, once with the vent open at constant pressure and once closed.",
)
RELIEF = (
    ("liquid_energy_start", "Internal energy of the liquid at the start.", "kJ/kg", "u_l1"),
    ("vapor_energy_start", "Internal energy of the vapour at the start.", "kJ/kg", "u_v1"),
    ("relief_liquid_density", "Density of the liquid at the relief pressure.", "kg/m**3", "ρ_l2"),
    ("relief_vapor_density", "Density of the vapour at the relief pressure.", "kg/m**3", "ρ_v2"),
    ("liquid_energy_relief", "Internal energy of the liquid at the relief pressure.", "kJ/kg", "u_l2"),
    ("vapor_energy_relief", "Internal energy of the vapour at the relief pressure.", "kJ/kg", "u_v2"),
)
DAY = 86400.0


def _formula(v, ctx):
    volume, fill, last = v["volume"], v["fill"], v["last_fill"]
    liquid, vapor, latent = v["liquid_density"], v["vapor_density"], v["latent_heat"] * 1000.0
    if vapor >= liquid:
        raise scope_error(CALC_ID, "the vapour is not lighter than the liquid.", "Check the two densities.")
    if last >= fill:
        raise scope_error(CALC_ID, "last_fill is not below fill.", "Check the two shares.")
    wall = v["insulation_flux"] * v["insulation_area"]
    heat = wall + v["support_heat"] + v["other_heat"]
    if heat <= 0.0:
        raise scope_error(CALC_ID, "no heat leaks in.", "Give the heat flux or the heat of the supports.")
    boiled = heat / latent
    vented = boiled * (1.0 - vapor / liquid)
    out = {
        "heat_leak": heat,
        "boil_off": vented * 3600.0,
        "boil_off_volume": vented / vapor * 3600.0,
        "daily_loss": boiled * DAY / (liquid * volume),
        "vented_time": (fill - last) * volume * liquid / boiled / DAY,
        "liquid_mass": fill * volume * liquid,
        "support_share": 1.0 - wall / heat,
    }
    if fill > 0.95:
        ctx.warn("full", "Filled above 95 %: the liquid swells when it warms up; check the filling limit.")
    given = [v[name] for name, *_ in RELIEF]
    if all(x is None for x in given):
        return out
    if any(x is None for x in given):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the closed vessel needs all six values of the two states.",
            hint="Give the four internal energies and the two densities at the relief pressure, or none of them.",
        )
    u_liquid, u_vapor, liquid2, vapor2, u_liquid2, u_vapor2 = given
    if vapor2 >= liquid2:
        raise scope_error(CALC_ID, "the vapour at relief is not lighter than the liquid.", "Check the densities.")
    mean = fill * liquid + (1.0 - fill) * vapor
    fill2 = (mean - vapor2) / (liquid2 - vapor2)
    if not 0.0 <= fill2 < 1.0:
        raise scope_error(
            CALC_ID,
            "the vessel is full of liquid, or dry, before the relief pressure is reached.",
            "Fill less, or take a lower relief pressure.",
        )
    if fill2 > 0.98:
        ctx.warn("nearly_solid", "The liquid fills more than 98 % at the relief pressure: fill less.")
    first = fill * liquid * u_liquid + (1.0 - fill) * vapor * u_vapor
    second = fill2 * liquid2 * u_liquid2 + (1.0 - fill2) * vapor2 * u_vapor2
    if second <= first:
        raise scope_error(CALC_ID, "the energy falls towards relief.", "Take the energies from one table.")
    out["closed_time"] = volume * (second - first) * 1000.0 / heat / DAY
    out["relief_fill"] = fill2
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Boil-off and hold time of a dewar or cryogenic transport tank",
        version="1.0.0",
        summary=(
            "Total heat leak of a vacuum insulated vessel for liquid nitrogen, oxygen, LNG or hydrogen, its "
            "boil-off per day, how long the liquid lasts with the vent open, and how long the closed vessel takes "
            "to its relief pressure."
        ),
        keywords=(
            "dewar hold time",
            "boil-off rate cryogenic tank",
            "cryogenic transport tank holding time",
            "LNG tank container hold time",
            "liquid nitrogen evaporation rate",
            "pressure rise closed cryogenic vessel",
            "杜瓦日蒸发率",
            "低温容器维持时间",
            "液氮蒸发量",
            "低温罐箱无损维持时间",
            "LNG 储罐升压时间",
            "静态蒸发率",
        ),
        inputs=(
            positive("volume", "Inner volume of the vessel.", "m**3", "V"),
            Param(
                "fill",
                "Share of the volume filled with liquid at the start.",
                unit="1",
                symbol="x_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "insulation_flux",
                "Heat flux through the insulation, for example from mechanical/H-9001.",
                unit="W/m**2",
                symbol="q",
                hard_min=0.0,
            ),
            positive("insulation_area", "Area of the insulation.", "m**2", "A"),
            Param(
                "support_heat",
                "Heat through supports and neck, for example from mechanical/H-9007.",
                unit="W",
                symbol="Q_s",
                hard_min=0.0,
            ),
            Param(
                "other_heat",
                "Heat through pipes, valves and instruments.",
                unit="W",
                symbol="Q_o",
                hard_min=0.0,
                default=0.0,
                default_reason="none",
            ),
            positive("liquid_density", "Density of the liquid at the start.", "kg/m**3", "ρ_l"),
            positive("vapor_density", "Density of the vapour at the start.", "kg/m**3", "ρ_v"),
            positive("latent_heat", "Heat of evaporation at the start.", "kJ/kg", "r"),
            Param(
                "last_fill",
                "Share of the volume still liquid when the vented vessel counts as empty.",
                unit="1",
                symbol="x_2",
                hard_min=0.0,
                hard_max=1.0,
                default=0.0,
                default_reason="until the last liquid",
            ),
            *(
                positive(name, text, unit, symbol, required=False)
                if unit == "kg/m**3"
                else Param(name, text, unit=unit, symbol=symbol, required=False)
                for name, text, unit, symbol in RELIEF
            ),
        ),
        outputs=(
            Output("heat_leak", "Heat that leaks in.", "W", "Q"),
            Output("boil_off", "Vapour vented.", "kg/h", "m_v"),
            Output("boil_off_volume", "Vapour vented, at the density of the vapour in the vessel.", "m**3/h", "V_v"),
            Output("daily_loss", "Liquid lost per day over the liquid of a full vessel.", "1", "b"),
            Output("vented_time", "Time until last_fill with the vent open.", "day", "τ_v"),
            Output("liquid_mass", "Liquid at the start.", "kg", "m_l"),
            Output("closed_time", "Time to the relief pressure with the vessel closed.", "day", "τ_c"),
            Output("relief_fill", "Share of the volume that is liquid then.", "1", "x_3"),
            Output("support_share", "Share of supports and pipes in the heat leak.", "1", "x_s"),
        ),
        formulas=(
            "Q = q·A + Q_s + Q_o",
            "m_v = Q/r·(1 − ρ_v/ρ_l), b = Q/r/(ρ_l·V)",
            "τ_v = (x_1 − x_2)·V·ρ_l·r/Q",
            "ρ = x_1·ρ_l + (1 − x_1)·ρ_v = x_3·ρ_l2 + (1 − x_3)·ρ_v2",
            "τ_c = V·[x_3·ρ_l2·u_l2 + (1 − x_3)·ρ_v2·u_v2 − x_1·ρ_l·u_l1 − (1 − x_1)·ρ_v·u_v1]/Q",
        ),
        assumptions=(
            "The heat leak stays the same; vented, the pressure stays the same.",
            "Closed, liquid and vapour stay at one temperature, on the saturation line at start and end.",
        ),
        limitations=(
            (
                "In a closed vessel at rest the liquid forms warm layers and the pressure rises faster than with "
                "mixing, often in half the time: approvals of transport tanks rest on tests."
            ),
            ("Liquid hydrogen: the change between its two spin states adds heat when the liquid was not catalysed."),
            "The internal energies have to come from one table with one reference state.",
            "The heat capacity of the vessel is left out, which is on the safe side.",
        ),
        sources=(HOLD,),
        related=(
            "mechanical/H-9001",
            "mechanical/H-9003",
            "mechanical/H-9007",
            "mechanical/T-9103",
        ),
        formula=_formula,
    )
)
