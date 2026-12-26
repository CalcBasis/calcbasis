"""mechanical/N-2202 — cooling load of glass, people, lights and appliances."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_CLTD, NPTEL_FENESTRATION, missing, scope_error

CALC_ID = "mechanical/N-2202"


def _formula(v, ctx):
    out = {}
    rows = v["glass"] or ()
    out["glass_load"] = sum(
        r["area"] * r["solar_heat_gain_factor"] * r["shading_coefficient"] * r["cooling_load_factor"] for r in rows
    )
    out["glass_area"] = sum(r["area"] for r in rows)
    people, sens, lat = v["people"], v["sensible_per_person"], v["latent_per_person"]
    if people is not None and (sens is None or lat is None):
        raise missing(CALC_ID, "the heat of a person is not given.", "Give sensible_per_person and latent_per_person.")
    out["people_sensible"] = people * sens * v["people_factor"] if people is not None else 0.0
    out["people_latent"] = people * lat if people is not None else 0.0
    lights = v["lighting_wattage"] or 0.0
    out["lighting_load"] = lights * v["usage_factor"] * v["ballast_factor"] * v["lighting_factor"]
    work = (v["appliance_wattage"] or 0.0) * v["appliance_usage"]
    out["appliance_sensible"] = work * (1.0 - v["appliance_latent"]) * v["appliance_factor"]
    out["appliance_latent"] = work * v["appliance_latent"]
    out["sensible"] = out["glass_load"] + out["people_sensible"] + out["lighting_load"] + out["appliance_sensible"]
    out["latent"] = out["people_latent"] + out["appliance_latent"]
    out["total"] = out["sensible"] + out["latent"]
    if out["total"] <= 0.0:
        raise scope_error(CALC_ID, "nothing was given that makes a load.", "Give glass, people, lights or appliances.")
    out["sensible_factor"] = out["sensible"] / out["total"]
    glass = (v["incident_radiation"], v["glass_transmittance"], v["glass_absorptance"], v["glass_transmission"])
    if any(x is not None for x in glass):
        if any(x is None for x in glass):
            raise missing(
                CALC_ID,
                "the glass is not fully described.",
                "Give incident_radiation, glass_transmittance, glass_absorptance and glass_transmission together.",
            )
        if v["glass_transmittance"] + v["glass_absorptance"] > 1.0:
            raise scope_error(
                CALC_ID, "the glass lets through and takes up more than all of the sun.", "Check τ and α."
            )
        share_in = v["glass_transmission"] / v["outside_coefficient"]
        if share_in > 1.0:
            ctx.warn(
                "film_small",
                "The U value is above the outside film, so more heat is said to flow in than was taken up.",
            )
        out["own_factor"] = v["incident_radiation"] * (v["glass_transmittance"] + v["glass_absorptance"] * share_in)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cooling load of glass, people, lights and appliances (SHGF, SC and CLF)",
        version="1.0.0",
        summary=(
            "Sun through glass with the maximum solar heat gain factor, the shading coefficient and the cooling "
            "load factor, and the load of people, lights and appliances with their own factors, split into "
            "sensible and latent."
        ),
        keywords=(
            "solar heat gain factor",
            "shading coefficient",
            "cooling load factor",
            "CLF method",
            "sun through glass",
            "load of people lights and appliances",
            "太阳得热因数",
            "遮阳系数",
            "冷负荷系数",
            "玻璃窗冷负荷",
            "人员照明设备冷负荷",
            "SHGF",
        ),
        inputs=(
            Param(
                "glass",
                "Windows and glass doors of the zone at this hour.",
                kind="table",
                min_rows=1,
                max_rows=40,
                required=False,
                fields=(
                    Param(
                        "area",
                        "Unshaded area of the glass.",
                        unit="m**2",
                        symbol="A",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "solar_heat_gain_factor",
                        "Maximum solar heat gain factor for this direction and month, from the tables.",
                        unit="W/m**2",
                        symbol="SHGF",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "shading_coefficient",
                        "Shading coefficient of this glass with its inside shade, from the tables. 1.0 for the reference single clear sheet.",
                        symbol="SC",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                        hard_max=1.2,
                    ),
                    Param(
                        "cooling_load_factor",
                        "Cooling load factor of the sun through this glass at this hour.",
                        symbol="CLF",
                        hard_min=0.0,
                        hard_max=1.2,
                    ),
                ),
            ),
            Param(
                "people",
                "Number of people in the zone.",
                symbol="N",
                hard_min=1.0,
                hard_max=20000.0,
                whole=True,
                required=False,
            ),
            Param(
                "sensible_per_person",
                "Sensible heat of one person: about 70 W sleeping, 60 W seated quiet, 75 W standing, 96 W teaching, 107 W walking at 3.5 km/h.",
                unit="W",
                symbol="q_s",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "latent_per_person",
                "Latent heat of one person: the rest of the total heat of 70 W sleeping, 100 W seated quiet, 150 W standing, 175 W teaching, 305 W walking at 3.5 km/h.",
                unit="W",
                symbol="q_l",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "people_factor",
                "Cooling load factor of the sensible heat of the people. The latent heat has no factor; it reaches the air at once.",
                symbol="CLF_p",
                hard_min=0.0,
                hard_max=1.2,
                default=1.0,
                default_reason="the people have been in the room long enough",
            ),
            Param(
                "lighting_wattage",
                "Wattage of the lights that are installed.",
                unit="W",
                symbol="W_l",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "usage_factor",
                "Share of the installed lights that is switched on.",
                symbol="F_u",
                hard_min=0.0,
                hard_max=1.0,
                default=1.0,
                default_reason="all of the lights are on",
            ),
            Param(
                "ballast_factor",
                "Ballast factor: 1.25 for fluorescent lights, 1.0 for incandescent ones.",
                symbol="F_b",
                hard_min=0.8,
                hard_max=1.5,
                default=1.0,
                default_reason="lights without a ballast",
            ),
            Param(
                "lighting_factor",
                "Cooling load factor of the lights at this hour.",
                symbol="CLF_l",
                hard_min=0.0,
                hard_max=1.2,
                default=1.0,
                default_reason="the lights have been on long enough",
            ),
            Param(
                "appliance_wattage",
                "Wattage of the appliances and the equipment that are installed.",
                unit="W",
                symbol="W_a",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "appliance_usage",
                "Share of the installed wattage that is really taken, at part load and over the hour.",
                symbol="F_a",
                hard_min=0.0,
                hard_max=1.0,
                default=1.0,
                default_reason="the nameplate is taken as it stands",
            ),
            Param(
                "appliance_factor",
                "Cooling load factor of the appliances. 1.0 for computers and printers, where the radiation is small.",
                symbol="CLF_a",
                hard_min=0.0,
                hard_max=1.2,
                default=1.0,
                default_reason="the radiation of the usual equipment is small",
            ),
            Param(
                "appliance_latent",
                "Share of the appliance heat that is latent: 0 for computers, 0.2 for a coffee brewer, 0.5 for a food warmer.",
                symbol="f_l",
                hard_min=0.0,
                hard_max=1.0,
                default=0.0,
                default_reason="dry equipment",
            ),
            Param(
                "incident_radiation",
                "Total solar radiation on the glass, to work out a solar heat gain factor of your own from the properties of the glass instead of reading it from a table.",
                unit="W/m**2",
                symbol="I_t",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "glass_transmittance",
                "Transmittance of the glass for the sun. 0.80 for a single clear sheet.",
                symbol="τ",
                hard_min=0.0,
                hard_max=1.0,
                required=False,
            ),
            Param(
                "glass_absorptance",
                "Absorptance of the glass for the sun. 0.12 for a single clear sheet.",
                symbol="α",
                hard_min=0.0,
                hard_max=1.0,
                required=False,
            ),
            Param(
                "glass_transmission",
                "Heat transfer coefficient (U value) of the glass, for the part of the absorbed heat that reaches the room.",
                unit="W/(m**2*K)",
                symbol="U",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "outside_coefficient",
                "Heat transfer coefficient on the outside of the glass.",
                unit="W/(m**2*K)",
                symbol="h_o",
                hard_min=0.0,
                hard_min_exclusive=True,
                default=23.0,
                default_reason="usual outside film of a wall in summer",
            ),
        ),
        outputs=(
            Output("glass_load", "Cooling load of the sun through all the glass.", "W", "Q_g"),
            Output("people_sensible", "Sensible cooling load of the people.", "W", "Q_ps"),
            Output("people_latent", "Latent cooling load of the people.", "W", "Q_pl"),
            Output("lighting_load", "Cooling load of the lights.", "W", "Q_l"),
            Output("appliance_sensible", "Sensible cooling load of the appliances.", "W", "Q_as"),
            Output("appliance_latent", "Latent cooling load of the appliances.", "W", "Q_al"),
            Output("sensible", "Sensible cooling load in all.", "W", "Q_s"),
            Output("latent", "Latent cooling load in all.", "W", "Q_lat"),
            Output("total", "Cooling load in all.", "W", "Q_t"),
            Output("sensible_factor", "Share of the load that is sensible.", "1", "SHF"),
            Output("glass_area", "Area of the glass.", "m**2", "A_g"),
            Output(
                "own_factor",
                "Solar heat gain factor from the properties of the glass that were given.",
                "W/m**2",
                "SHGF_c",
            ),
        ),
        formulas=(
            "Q_g = Σ A·SHGF·SC·CLF",
            "Q_ps = N·q_s·CLF_p, Q_pl = N·q_l",
            "Q_l = W_l·F_u·F_b·CLF_l",
            "Q_as = W_a·F_a·(1 − f_l)·CLF_a, Q_al = W_a·F_a·f_l",
            "SHGF_c = I_t·(τ + α·U/h_o)",
            "SHF = Q_s/(Q_s + Q_lat)",
        ),
        assumptions=(
            (
                "The latent heat of the people and of the appliances reaches the air at once, so it has no cooling "
                "load factor."
            ),
            (
                "The tables of the solar heat gain factor, of the shading coefficient and of the cooling load factors "
                "hold for the conditions under which they were made."
            ),
        ),
        limitations=(
            (
                "The tables themselves are not part of this calculation; they are inputs. The lecture prints a table "
                "of maximum factors for 32° north only, and tables for other latitudes are in the ASHRAE handbooks."
            ),
            (
                "The shading coefficient covers inside shades. For an overhang or side fins work out the sunlit area "
                "first with mechanical/H-7204 and give that area."
            ),
            (
                "Conduction through the glass is not in here. Put the glass in as a part of mechanical/N-2201 with "
                "its own temperature difference."
            ),
            (
                "The factor from the properties of the glass is for one sheet with the same properties for direct, "
                "diffuse and reflected radiation, as the lecture assumes."
            ),
        ),
        sources=(
            NPTEL_FENESTRATION,
            NPTEL_CLTD,
        ),
        related=(
            "mechanical/N-2201",
            "mechanical/N-2104",
            "mechanical/N-2103",
            "mechanical/N-2204",
            "mechanical/H-7203",
        ),
        formula=_formula,
    )
)
