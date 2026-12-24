"""mechanical/L-4303 — design wind speed, pressure and force to IS 875 (Part 3):2015."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._in_codes import indian

CALC_ID = "mechanical/L-4303"

# basic wind speed zone (m/s): A and B of the k1 equation below Table 1
RISK = {
    "33": (83.2, 9.2),
    "39": (84.0, 14.0),
    "44": (88.0, 18.0),
    "47": (88.0, 20.5),
    "50": (88.8, 22.8),
    "55": (90.8, 27.3),
}


def risk_coefficient(zone, life, probability):
    """k1 of the equation in the note to Table 1."""
    a, b = RISK[zone]
    return (a - b * math.log(-math.log(1.0 - probability) / life)) / (a + 4.0 * b)


def area_factor(area):
    """K_a of Table 4, linear between the printed areas."""
    if area <= 10.0:
        return 1.0
    if area <= 25.0:
        return 1.0 - 0.1 * (area - 10.0) / 15.0
    return max(0.8, 0.9 - 0.1 * (area - 25.0) / 75.0)


def _formula(v, ctx):
    zone = v["basic_wind_speed"]
    k1 = v["risk_factor"]
    if k1 is None:
        k1 = (
            1.0
            if v["design_life"] == 50.0 and v["risk_level"] == 0.63
            else risk_coefficient(zone, v["design_life"], v["risk_level"])
        )
    offshore = 1.15 if v["offshore"] == "yes" else 1.0
    speed = float(zone) * k1 * v["terrain_factor"] * v["topography_factor"] * v["cyclone_factor"] * offshore
    pressure = 0.6 * speed**2 / 1000.0
    averaging = 1.0 if v["tributary_area"] is None else area_factor(v["tributary_area"])
    if v["cyclone_factor"] > 1.0 and v["directionality_factor"] < 1.0:
        ctx.warn("directionality_in_cyclone_region", "In regions affected by cyclones K_d is 1.0 (7.2.1).")
    reduction = v["directionality_factor"] * averaging * v["combination_factor"]
    if reduction < 0.7:
        ctx.warn("minimum_pressure", "The product K_d K_a K_c is below 0.70, so p_d = 0.70 p_z is used (7.2).")
        reduction = 0.7
    design = reduction * pressure
    out = {
        "design_wind_speed": speed,
        "wind_pressure": pressure,
        "design_pressure": design,
        "risk_coefficient": k1,
        "area_factor": averaging,
    }
    if v["external_coefficient"] is not None:
        net = v["external_coefficient"] - v["internal_coefficient"]
        out["net_pressure"] = net * design
        if v["area"] is not None:
            out["surface_force"] = net * design * v["area"]
    if v["force_coefficient"] is not None:
        if v["area"] is None:
            raise CalcError("missing_input", f"{CALC_ID}: force_coefficient needs area.", hint="Give the effective frontal area of the building or strip.")  # fmt: skip
        out["total_force"] = v["force_coefficient"] * design * v["area"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Design wind speed, pressure and force (IS 875 Part 3:2015)",
        version="2.0.0",
        summary="Design wind speed from the basic wind speed of India with the factors for risk, terrain, topography and cyclones, the design wind pressure and the force on a surface or a whole building to IS 875 (Part 3):2015.",
        keywords=(
            "IS 875 Part 3",
            "Indian wind code",
            "design wind speed India",
            "risk coefficient k1",
            "terrain factor k2",
            "topography factor k3",
            "basic wind speed zone",
            "cyclone importance factor k4",
            "wind directionality factor Kd",
            "area averaging factor Ka",
            "印度风荷载",
            "印度规范 IS 875",
            "设计风速",
            "风险系数 k1",
        ),
        inputs=(
            Param(
                "basic_wind_speed",
                "Basic wind speed of the zone in m/s, from the map in Part 6, Section 1 of the National Building Code of India 2016 (amendment 2 deleted the map of the code itself) or from Annex A of the code for cities.",
                kind="choice",
                choices=("33", "39", "44", "47", "50", "55"),
            ),
            Param(
                "terrain_factor",
                "Factor for terrain category and height, from Table 2 of the code. The 2015 edition has no size classes.",
                symbol="k_2",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param(
                "topography_factor",
                "Factor for hills, ridges and cliffs, from Annex C of the code.",
                symbol="k_3",
                default=1.0,
                default_reason="Upwind slope of 3 degrees or less.",
                hard_min=1.0,
                hard_max=1.36,
            ),
            Param(
                "cyclone_factor",
                "Importance factor for the belt of about 60 km along the east coast and the coast of Gujarat: 1.30 for structures needed after a cyclone, such as shelters, hospitals, schools and communication towers, 1.15 for industrial structures, 1.00 for all others.",
                symbol="k_4",
                default=1.0,
                default_reason="Outside the cyclone belt, or an ordinary structure in it (6.3.4).",
                hard_min=1.0,
                hard_max=1.3,
            ),
            Param(
                "directionality_factor",
                "Wind directionality factor: 0.90 may be used for buildings, signs, lattice frames and trussed towers; 1.0 for round forms, in cyclone regions and with local pressure coefficients.",
                symbol="K_d",
                default=1.0,
                default_reason="No reduction, on the safe side.",
                hard_min=0.9,
                hard_max=1.0,
            ),
            Param(
                "tributary_area",
                "Tributary area of the frame, member or panel for the area averaging factor of Table 4. Leave out for no reduction, which is on the safe side.",
                unit="m^2",
                symbol="A_t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "combination_factor",
                "Combination factor: 0.90 may be used for frames of clad buildings when the roof is under pressure and the inside under suction, or the other way round; otherwise 1.0.",
                symbol="K_c",
                default=1.0,
                default_reason="No reduction, on the safe side.",
                hard_min=0.9,
                hard_max=1.0,
            ),
            Param(
                "risk_factor",
                "Risk coefficient if it is already known; it replaces the design life and the risk level.",
                symbol="k_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param(
                "design_life",
                "Design life of the structure in years: 5 for temporary, 25 for low hazard, 50 for general, 100 for important structures.",
                symbol="N",
                default=50.0,
                default_reason="General buildings and structures.",
                hard_min=1.0,
                hard_max=1000.0,
            ),
            Param(
                "risk_level",
                "Probability that the wind speed is exceeded at least once in the design life.",
                symbol="P_N",
                default=0.63,
                default_reason="Normal level of the code.",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.99,
            ),
            Param(
                "offshore",
                "Whether the site is at sea, up to about 200 km off the coast.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="On land.",
            ),
            Param(
                "external_coefficient",
                "External pressure coefficient of the surface.",
                symbol="C_pe",
                required=False,
                hard_min=-5.0,
                hard_max=5.0,
            ),
            Param(
                "internal_coefficient",
                "Internal pressure coefficient, with its sign.",
                symbol="C_pi",
                default=0.0,
                default_reason="No internal pressure.",
                hard_min=-2.0,
                hard_max=2.0,
            ),
            Param(
                "force_coefficient",
                "Force coefficient of the whole building or structure.",
                symbol="C_f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "area",
                "Area of the surface, or effective frontal area for the force coefficient.",
                unit="m^2",
                symbol="A",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("design_wind_speed", "Design wind speed at the height.", "m/s", "V_z"),
            Output("wind_pressure", "Wind pressure at the height, before the factors K.", "kN/m^2", "p_z"),
            Output("design_pressure", "Design wind pressure, at least 0.70 p_z.", "kN/m^2", "p_d"),
            Output("risk_coefficient", "Risk coefficient used.", "1", "k_1"),
            Output("area_factor", "Area averaging factor used.", "1", "K_a"),
            Output("net_pressure", "Net pressure on the surface, positive towards it.", "kN/m^2", "p_n"),
            Output("surface_force", "Force on the surface, positive towards it.", "kN", "F_s"),
            Output("total_force", "Force on the whole building or strip.", "kN", "F"),
        ),
        formulas=(
            "V_z = V_b k_1 k_2 k_3 k_4 (× 1.15 offshore)",
            "p_z = 0.6 V_z² (N/m²)",
            "p_d = K_d K_a K_c p_z ≥ 0.70 p_z",
            "K_a = 1.0 up to 10 m², 0.9 at 25 m², 0.8 from 100 m², linear between",
            "k_1 = [A − B ln(−ln(1 − P_N) / N)] / (A + 4 B)",
            "p_n = (C_pe − C_pi) p_d, F_s = p_n A, F = C_f p_d A",
        ),
        assumptions=(
            "The speed up to 10 m above ground is taken as constant.",
            "For N = 50 years and P_N = 0.63 the coefficient is 1.0.",
        ),
        limitations=(
            "The wind map, Table 2 and the tables of pressure and force coefficients are not included.",
            "Slender structures also need the gust factor method and a check for vortex shedding (sections 9 and 10 of the code).",
        ),
        sources=(
            indian(
                "IS 875 (Part 3):2015, Design loads (other than earthquake) for buildings and structures: Code of practice, Part 3 Wind loads, with amendments 1 (2016) and 2 (2020)",
                "6.3, 6.3.1, 6.3.3, 6.3.4, 6.6, 7.2, 7.2.1, 7.2.2, 7.3.1, 7.3.3.13, 7.4, Table 1 with its note, Table 4",
                "Design wind speed, risk coefficient with A and B, cyclone factor, wind pressure 0.6 V², factors K_d, K_a and K_c with the lower limit 0.70, offshore factor 1.15 and forces.",
                year=2015,
                url="https://archive.org/details/gov.in.is.875.3.2015",
            ),
        ),
        related=(
            "mechanical/L-4001",
            "mechanical/L-4307",
        ),
        formula=_formula,
    )
)
