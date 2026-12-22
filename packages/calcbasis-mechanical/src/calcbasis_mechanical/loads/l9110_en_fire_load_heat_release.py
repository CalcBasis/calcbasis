"""mechanical/L-9110 — design fire load density and rate of heat release, EN 1991-1-2 Annex E."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._en_wind import interpolate

CALC_ID = "mechanical/L-9110"

AREA_FACTOR = ((25.0, 1.10), (250.0, 1.50), (2500.0, 1.90), (5000.0, 2.00), (10000.0, 2.13))
OCCUPANCY = {
    "museum_gallery_pool": 0.78,
    "office_residence_hotel": 1.00,
    "machinery_manufacture": 1.22,
    "chemical_laboratory_painting": 1.44,
    "fireworks_paint_manufacture": 1.66,
}
GROWTH = {"slow": 600.0, "medium": 300.0, "fast": 150.0, "ultra_fast": 75.0}
MEASURES = {
    "sprinklers": {"no": 1.0, "yes": 0.61, "yes_one_supply": 0.61 * 0.87, "yes_two_supplies": 0.61 * 0.7},
    "detection": {"none": 1.0, "heat": 0.87, "smoke": 0.73},
    "alarm_transmission": {"no": 1.0, "yes": 0.87},
    "fire_brigade": {"none": 1.0, "off_site": 0.78, "works": 0.61},
    "access_routes": {"normal": 1.0, "staircase_overpressure": 0.9, "missing": 1.5},
    "fire_fighting_devices": {"present": 1.0, "missing": 1.5},
    "smoke_exhaust": {"present": 1.0, "missing": 1.5},
}


def heat_release(energy, peak, growth):
    """Peak rate (MW), and times (s) of the end of growth, start of decay and end, for t² growth to a plateau."""
    t1 = growth * math.sqrt(peak)
    if peak * t1 / 3.0 >= 0.7 * energy:
        t1 = (2.1 * energy * growth**2) ** (1.0 / 3.0)
        peak = (t1 / growth) ** 2
        t2 = t1
    else:
        t2 = t1 + (0.7 * energy - peak * t1 / 3.0) / peak
    return peak, t1, t2, t2 + 0.6 * energy / peak


def _formula(v, ctx):
    area = v["floor_area"]
    q1 = interpolate(AREA_FACTOR, area)
    if area < 25.0:
        ctx.warn("small_compartment", "Below 25 m² the factor of 25 m² is used.")
    q2 = OCCUPANCY[v["occupancy_risk"]]
    measures = math.prod(table[v[name]] for name, table in MEASURES.items())
    design = v["fire_load_density"] * v["combustion_factor"] * q1 * q2 * measures
    out = {
        "design_fire_load": design,
        "area_factor": q1,
        "occupancy_factor": q2,
        "measures_factor": measures,
    }
    if v["growth_rate"] is None:
        return out
    if v["heat_release_density"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the heat release needs heat_release_density.",
            hint="Take RHR_f from Table E.5, 250 or 500 kW/m².",
        )
    if (v["opening_area"] is None) != (v["opening_height"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: opening_area and opening_height go together.",
            hint="Give both for the ventilation limit, or neither.",
        )
    fire_area = area if v["fire_area"] is None else v["fire_area"]
    if fire_area > area:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the fire is larger than the floor.", hint="Give fire_area up to floor_area."
        )
    peak = v["heat_release_density"] * fire_area / 1000.0
    out["fuel_controlled_rate"] = peak
    if v["opening_area"] is not None:
        limit = 0.10 * v["combustion_factor"] * 17.5 * v["opening_area"] * math.sqrt(v["opening_height"])
        out["ventilation_rate"] = limit
        if limit < peak:
            peak = limit
            ctx.warn(
                "ventilation_controlled",
                "The openings limit the heat release; the curve is longer for the same fire load.",
            )
    energy = design * fire_area
    growth = GROWTH[v["growth_rate"]]
    top, t1, t2, t3 = heat_release(energy, peak, growth)
    if top < peak:
        ctx.warn("no_plateau", "70 % of the fire load burns before the plateau is reached.")
    if q2 != 1.0:
        ctx.warn("growth_values", "The growth rates and RHR_f of Table E.5 hold for an occupancy factor of 1.0.")
    out.update(peak_heat_release=top, fire_energy=energy, growth_end=t1, decay_start=t2, fire_end=t3)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Design fire load density and heat release rate (EN 1991-1-2 Annex E)",
        version="1.0.0",
        summary="Design fire load density from the characteristic fire load with the factors for compartment size, occupancy and fire fighting measures of EN 1991-1-2 Annex E, and the heat release curve: growth, plateau, ventilation limit and decay.",
        keywords=(
            "EN 1991-1-2",
            "fire load density",
            "heat release rate",
            "RHR",
            "t-squared fire",
            "design fire",
            "Annex E",
            "火灾荷载密度",
            "热释放速率",
            "设计火灾荷载",
            "火灾增长系数",
        ),
        inputs=(
            Param(
                "fire_load_density",
                "Characteristic fire load density per floor area, for example of Table E.4.",
                unit="MJ/m^2",
                symbol="q_f,k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "floor_area",
                "Floor area of the fire compartment.",
                unit="m^2",
                symbol="A_f",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10000.0,
            ),
            Param(
                "occupancy_risk",
                "Occupancy, for the danger of fire activation.",
                kind="choice",
                choices=tuple(OCCUPANCY),
            ),
            Param(
                "combustion_factor",
                "Combustion factor.",
                symbol="m",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                default=0.8,
                default_reason="Mainly cellulosic materials.",
            ),
            Param(
                "sprinklers",
                "Automatic water extinguishing system, with one or two independent water supplies.",
                kind="choice",
                choices=tuple(MEASURES["sprinklers"]),
                default="no",
                default_reason="No reduction.",
            ),
            Param(
                "detection",
                "Automatic fire detection and alarm.",
                kind="choice",
                choices=tuple(MEASURES["detection"]),
                default="none",
                default_reason="No reduction.",
            ),
            Param(
                "alarm_transmission",
                "Automatic alarm transmission to the fire brigade.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="No reduction.",
            ),
            Param(
                "fire_brigade",
                "Fire brigade: works brigade or off-site brigade.",
                kind="choice",
                choices=tuple(MEASURES["fire_brigade"]),
                default="none",
                default_reason="No reduction.",
            ),
            Param(
                "access_routes",
                "Safe access routes; staircase_overpressure when staircases are put under overpressure at a fire alarm.",
                kind="choice",
                choices=tuple(MEASURES["access_routes"]),
                default="normal",
                default_reason="Should almost always be present.",
            ),
            Param(
                "fire_fighting_devices",
                "Fire fighting devices.",
                kind="choice",
                choices=("present", "missing"),
                default="present",
                default_reason="Should almost always be present.",
            ),
            Param(
                "smoke_exhaust",
                "Smoke exhaust system in staircases.",
                kind="choice",
                choices=("present", "missing"),
                default="present",
                default_reason="Should almost always be present.",
            ),
            Param(
                "growth_rate",
                "Fire growth rate, for the heat release curve.",
                kind="choice",
                choices=tuple(GROWTH),
                required=False,
            ),
            Param(
                "heat_release_density",
                "Largest heat release rate per area of fire (Table E.5).",
                unit="kW/m^2",
                symbol="RHR_f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fire_area",
                "Largest area of the fire. Default: the whole floor.",
                unit="m^2",
                symbol="A_fi",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "opening_area",
                "Area of the openings in the walls.",
                unit="m^2",
                symbol="A_v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "opening_height",
                "Mean height of the openings.",
                unit="m",
                symbol="h_eq",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("design_fire_load", "Design fire load density per floor area.", "MJ/m^2", "q_f,d"),
            Output("area_factor", "Factor for the size of the compartment.", "1", "δ_q1"),
            Output("occupancy_factor", "Factor for the type of occupancy.", "1", "δ_q2"),
            Output("measures_factor", "Product of the factors for fire fighting measures.", "1", "δ_n"),
            Output("peak_heat_release", "Largest heat release rate.", "MW", "Q_max"),
            Output("fuel_controlled_rate", "Plateau of a fuel-controlled fire.", "MW", "Q_fuel"),
            Output("ventilation_rate", "Limit set by the openings.", "MW", "Q_vent"),
            Output("fire_energy", "Energy of the design fire load on the fire area.", "MJ", "E"),
            Output("growth_end", "Time at the end of growth.", "s", "t_1"),
            Output("decay_start", "Time at which 70 % is burnt and decay starts.", "s", "t_2"),
            Output("fire_end", "Time at which the fire load is burnt.", "s", "t_3"),
        ),
        formulas=(
            "q_f,d = q_f,k m δ_q1 δ_q2 δ_n, δ_n = Π δ_ni",
            "growth: Q = (t/t_α)² MW, t_α = 600, 300, 150, 75 s",
            "Q_max = min(RHR_f A_fi, 0.10 m H_u A_v √h_eq), H_u = 17.5 MJ/kg",
            "E = q_f,d A_fi, t_1 = t_α √Q_max",
            "t_2 = t_1 + (0.7 E − Q_max t_1/3)/Q_max, t_3 = t_2 + 0.6 E/Q_max",
            "no plateau: t_1 = t_2 = (2.1 E t_α²)^(1/3), Q_max = (t_1/t_α)²",
        ),
        assumptions=(
            "The factor for the compartment size is interpolated linearly between the areas of Table E.1; the standard gives only the five values.",
            "The combustion factor also enters the ventilation limit, for which the standard uses 0.8.",
        ),
        limitations=(
            "Annex E is informative; many National Annexes replace it or do not allow the reduction factors.",
            "The fire loads of Tables E.3 and E.4 are not included.",
            "The times follow from the shape of the curve in E.4 by integration; the standard gives no closed formulas for them.",
        ),
        sources=(
            Source(
                title="EN 1991-1-2:2002, Eurocode 1: Actions on structures — Part 1-2: General actions — Actions on structures exposed to fire",
                publisher="CEN",
                license_status="method_cited",
                section="Annex E: E.1, E.4, expressions (E.1), (E.5), (E.6), Tables E.1 and E.2",
                note="Factors and growth times read from the page images of a public PDF copy.",
            ),
        ),
        related=(
            "mechanical/G-8401",
            "mechanical/G-8416",
        ),
        formula=_formula,
    )
)
