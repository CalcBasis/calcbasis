"""mechanical/P-916 — normal and emergency venting of atmospheric storage tanks (API 2000 / ISO 28300 form)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-916"

API_2000 = Source(
    title="API Standard 2000, Venting Atmospheric and Low-pressure Storage Tanks, 7th edition (identical in "
    "method to ISO 28300): normal venting for liquid movement and thermal effects, emergency venting for fire",
    license_status="method_cited",
    note="The standard was not read. The Y-factors, the C-factor table and the outbreathing relations were "
    "checked 2026-12-15 against two valve makers' public summaries of the 7th edition (Emerson, 'Tank "
    "Blanketing Pressure Regulation Calculations'; CN Control Valve, 'Tank blanketing breather valve API "
    "2000 7th edition'), which give them in US units; the SI forms used here follow by unit conversion. "
    "The thermal inbreathing relation C·V_tk^0.7·R_i is from memory and reproduces the example in the "
    "second summary (50 000 bbl tank, C = 6.5, more than 130 000 SCFH). The 5 kPa vapour pressure limit "
    "for doubling the filling term is from the first summary.",
    url="https://cncontrolvalve.com/tank-blanketing-breather-valve-api-2000-7th-edition/",
)
API_2000_FIRE = Source(
    title="API Standard 2000, 5th edition (1998), section 4.3.3.2 and tables 3 and 4: heat input from fire "
    "exposure against wetted area, environmental factors",
    license_status="method_cited",
    note="Read 2026-12-15 from the copy published by Public.Resource.Org (scanned text, some digits "
    "uncertain). The heat input steps are 20 000·A, 199 300·A^0.566, 963 400·A^0.338 and 21 000·A^0.82 in "
    "Btu/h and ft², with limits at 200, 1000 and 2800 ft²; the SI constants used here (63 150, 224 200, "
    "630 400, 43 200 in W and m², limits 18.6, 93 and 260 m²) are the values of the later SI editions, "
    "from memory, and agree with the conversion. The constant 4 129 700 W above 260 m² for tanks designed "
    "for 7 kPa gauge or less is from memory. The air-equivalent flow is derived here from the vapour rate "
    "with normal conditions of 0 °C and 101.325 kPa (coefficient 907; the standard prints about 906.6). "
    "With hexane this gives values 2.9 % above the 5th edition table 3B, which used a different volume "
    "basis.",
    url="https://law.resource.org/pub/us/cfr/ibr/002/api.2000.1998.pdf",
)

LATITUDES = ("below_42", "42_to_58", "above_58")
VOLATILITY = ("nonvolatile", "volatile")
VAPOUR_CLASSES = ("hexane_like", "higher_or_unknown")
Y_FACTOR = {"below_42": 0.32, "42_to_58": 0.25, "above_58": 0.20}
# latitude: (hexane-like below 25 °C, hexane-like at 25 °C or above, higher or unknown at any temperature)
C_FACTOR = {"below_42": (4.0, 6.5, 6.5), "42_to_58": (3.0, 5.0, 5.0), "above_58": (2.5, 4.0, 4.0)}

M_AIR = 28.96
NORMAL_MOLAR_VOLUME = 22.414  # m³/kmol at 0 °C and 101.325 kPa
HEXANE = {"latent_heat": 334.9, "molar_mass": 86.17, "temperature": 15.6}  # kJ/kg, g/mol, °C


def c_factor(latitude: str, vapour_class: str, storage_temp_c: float) -> float:
    low, high, other = C_FACTOR[latitude]
    if vapour_class == "higher_or_unknown":
        return other
    return low if storage_temp_c < 25.0 else high


def fire_heat_input(area_m2: float, design_pressure_kpa: float | None) -> float:
    """Heat input in W from the wetted area in m²."""
    if area_m2 < 18.6:
        return 63150.0 * area_m2
    if area_m2 < 93.0:
        return 224200.0 * area_m2**0.566
    if area_m2 < 260.0:
        return 630400.0 * area_m2**0.338
    if design_pressure_kpa is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a wetted area of 260 m² or more needs design_pressure.",
            hint="Give the tank design pressure (gauge). Above 7 kPa the heat input keeps rising with area; "
            "at or below 7 kPa it is constant.",
        )
    if design_pressure_kpa > 7.0:
        return 43200.0 * area_m2**0.82
    return 4129700.0


def air_equivalent(heat_w: float, factor: float, latent_j_kg: float, temp_k: float, molar_mass: float) -> float:
    """Normal m³/h of air equivalent to the vapour generated."""
    vapour = heat_w * factor / latent_j_kg  # kg/s
    return 3600.0 * NORMAL_MOLAR_VOLUME * vapour * math.sqrt(temp_k / (molar_mass * M_AIR * 273.15))


def _formula(v, ctx):
    volume = v["tank_volume"]
    latitude = v["latitude_band"]
    ri = v["insulation_factor"]
    fill = v["fill_rate"] or 0.0
    empty = v["empty_rate"] or 0.0
    if fill > 0.0 and v["liquid_volatility"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: fill_rate needs liquid_volatility.",
            hint="Say nonvolatile (vapour pressure up to 5 kPa at storage temperature) or volatile.",
        )
    y = Y_FACTOR[latitude]
    c = c_factor(latitude, v["vapour_pressure_class"], v["storage_temperature"])
    out_liquid = fill * (2.0 if v["liquid_volatility"] == "volatile" else 1.0)
    out_thermal = y * volume**0.9 * ri
    in_liquid = empty
    in_thermal = c * volume**0.7 * ri
    out = {
        "outbreathing_liquid": out_liquid,
        "outbreathing_thermal": out_thermal,
        "outbreathing_total": out_liquid + out_thermal,
        "inbreathing_liquid": in_liquid,
        "inbreathing_thermal": in_thermal,
        "inbreathing_total": in_liquid + in_thermal,
        "y_factor": y,
        "c_factor": c,
    }
    if volume > 30000.0:
        ctx.warn(
            "large_tank",
            "The tank is larger than 30 000 m³. The thermal relations were derived for tanks up to about that "
            "size; check against a detailed thermal study.",
        )
    area = v["wetted_area"]
    fire_inputs = ("latent_heat", "vapour_molar_mass", "vapour_temperature")
    given = [v[n] is not None for n in fire_inputs]
    if area is None:
        if any(given) or v["design_pressure"] is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: fire inputs were given without wetted_area.",
                hint="Give wetted_area to get the emergency venting, or remove the fire inputs.",
            )
        return out
    if any(given) and not all(given):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: latent_heat, vapour_molar_mass and vapour_temperature must be given together.",
            hint="Give all three for the stored liquid, or none to use hexane.",
        )
    if all(given):
        latent, molar, temp = v["latent_heat"], v["vapour_molar_mass"], v["vapour_temperature"]
    else:
        latent, molar, temp = HEXANE["latent_heat"], HEXANE["molar_mass"], HEXANE["temperature"]
        ctx.warn(
            "hexane_basis",
            "No vapour properties were given: the emergency venting is for hexane (latent heat 334.9 kJ/kg, "
            "86.17 g/mol, 15.6 °C), the usual basis of the tabulated values.",
        )
    heat = fire_heat_input(area, v["design_pressure"])
    out["fire_heat_input"] = heat / 1e3
    out["emergency_venting"] = air_equivalent(heat, v["environment_factor"], latent * 1e3, temp + 273.15, molar)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Storage tank venting (API 2000)",
        version="1.0.0",
        summary=(
            "Normal venting of an atmospheric or low-pressure storage tank in the form of API 2000 and "
            "ISO 28300: outbreathing and inbreathing from liquid movement and from weather changes, in normal "
            "cubic metres of air per hour. With a wetted area it adds the emergency venting for fire exposure."
        ),
        keywords=(
            "API 2000",
            "ISO 28300",
            "tank venting",
            "inbreathing",
            "outbreathing",
            "breather valve sizing",
            "emergency vent",
            "储罐呼吸量",
            "呼吸阀",
            "紧急泄放",
        ),
        inputs=(
            Param(
                "tank_volume",
                "Tank volume V_tk.",
                unit="m**3",
                symbol="V_tk",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "latitude_band",
                "Latitude of the site: below_42, 42_to_58 or above_58 degrees. No default.",
                kind="choice",
                choices=LATITUDES,
            ),
            Param(
                "vapour_pressure_class",
                "hexane_like: vapour pressure similar to or below hexane. higher_or_unknown: more volatile, or "
                "not known. No default.",
                kind="choice",
                choices=VAPOUR_CLASSES,
            ),
            Param(
                "storage_temperature",
                "Average storage temperature. It selects the C-factor column (below 25 °C, or 25 °C and above).",
                unit="degC",
                symbol="T_s",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "fill_rate",
                "Maximum filling rate. Optional; without it the liquid movement part of outbreathing is zero.",
                unit="m**3/h",
                symbol="V_pf",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "empty_rate",
                "Maximum emptying rate. Optional; without it the liquid movement part of inbreathing is zero.",
                unit="m**3/h",
                symbol="V_pe",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "liquid_volatility",
                "nonvolatile: vapour pressure up to 5 kPa at storage temperature. volatile: above 5 kPa, which "
                "doubles the filling term. Needed with fill_rate.",
                kind="choice",
                choices=VOLATILITY,
                required=False,
            ),
            Param(
                "insulation_factor",
                "Reduction factor for insulation R_i, from the standard's formulas for full or partial insulation.",
                symbol="R_i",
                default=1.0,
                default_reason="a tank without insulation",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "wetted_area",
                "Wetted surface exposed to fire: for a vertical tank the shell up to 9.14 m above grade, 75 % "
                "of the surface of a horizontal tank, 55 % of a sphere. Optional, for emergency venting.",
                unit="m**2",
                symbol="A_w",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "environment_factor",
                "Environmental factor F: 1.0 bare tank, 0.3, 0.15 or 0.075 for 50, 100 or 150 mm of fire-"
                "resistant insulation, 0.03 earth-covered above grade, 0.5 with remote impounding.",
                symbol="F",
                default=1.0,
                default_reason="a bare tank; water sprays and depressuring earn no credit",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "design_pressure",
                "Tank design pressure, gauge. Needed only when the wetted area is 260 m² or more.",
                unit="kPa",
                symbol="p_d",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "latent_heat",
                "Latent heat of vaporisation of the stored liquid at relieving conditions. Optional, with the "
                "next two; without them hexane is used.",
                unit="kJ/kg",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "vapour_molar_mass",
                "Molar mass of the vapour.",
                unit="g/mol",
                symbol="M",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "vapour_temperature",
                "Temperature of the relieving vapour.",
                unit="degC",
                symbol="T",
                required=False,
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("outbreathing_total", "Normal outbreathing, air at normal conditions.", "m**3/h", "V_out"),
            Output("inbreathing_total", "Normal inbreathing, air at normal conditions.", "m**3/h", "V_in"),
            Output("outbreathing_liquid", "Outbreathing from filling.", "m**3/h", "V_op"),
            Output("outbreathing_thermal", "Outbreathing from warming.", "m**3/h", "V_OT"),
            Output("inbreathing_liquid", "Inbreathing from emptying.", "m**3/h", "V_ip"),
            Output("inbreathing_thermal", "Inbreathing from cooling.", "m**3/h", "V_IT"),
            Output("y_factor", "Latitude factor for outbreathing.", "1", "Y", intermediate=True),
            Output("c_factor", "Factor for inbreathing.", "1", "C", intermediate=True),
            Output("fire_heat_input", "Heat input from fire (with a wetted area).", "kW", "Q"),
            Output(
                "emergency_venting",
                "Emergency venting for fire, air at normal conditions (with a wetted area).",
                "m**3/h",
                "q",
            ),
        ),
        formulas=(
            "V_op = V_pf (nonvolatile), 2·V_pf (volatile)",
            "V_OT = Y·V_tk^0.9·R_i",
            "V_ip = V_pe",
            "V_IT = C·V_tk^0.7·R_i",
            "V_out = V_op + V_OT",
            "V_in = V_ip + V_IT",
            "Q = 63150·A_w; 224200·A_w^0.566; 630400·A_w^0.338; 43200·A_w^0.82 or 4129700",
            "q = 907·(Q·F/L)·√(T/M)",
        ),
        assumptions=(
            "Flows are normal cubic metres per hour of air (0 °C, 101.325 kPa). In the formulas V_tk is in m³, "
            "V_pf and V_pe in m³/h, Q in W, L in J/kg, T in K and M in kg/kmol.",
            "The heat input steps change at 18.6, 93 and 260 m² of wetted area; from 260 m² it is "
            "43200·A_w^0.82 for a design pressure above 7 kPa gauge and constant below.",
            "The stored liquid is below its boiling point and is not fed hotter than the tank contents.",
        ),
        limitations=(
            "Flashing feed, hot feed, blanketing gas failure, control valve failure and other upset cases must "
            "be added separately.",
            "Refrigerated tanks and tanks with design pressure above 103 kPa gauge are outside the method.",
            "The result is the required flow. The vent or breather valve itself is chosen from the maker's "
            "capacity curves at the allowed tank pressure and vacuum.",
        ),
        sources=(API_2000, API_2000_FIRE),
        related=("mechanical/P-909", "mechanical/P-910", "mechanical/P-901"),
        formula=_formula,
    )
)
