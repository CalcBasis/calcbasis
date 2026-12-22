"""mechanical/L-4303 — design wind speed, pressure and force to IS 875 (Part 3):1987."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._in_codes import indian, warn_edition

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
    speed = float(zone) * k1 * v["terrain_factor"] * v["topography_factor"] * offshore
    pressure = 0.6 * speed**2 / 1000.0
    out = {"design_wind_speed": speed, "design_pressure": pressure, "risk_coefficient": k1}
    if v["external_coefficient"] is not None:
        net = v["external_coefficient"] - v["internal_coefficient"]
        out["net_pressure"] = net * pressure
        if v["area"] is not None:
            out["surface_force"] = net * pressure * v["area"]
    if v["force_coefficient"] is not None:
        if v["area"] is None:
            raise CalcError("missing_input", f"{CALC_ID}: force_coefficient needs area.", hint="Give the effective frontal area of the building or strip.")  # fmt: skip
        out["total_force"] = v["force_coefficient"] * pressure * v["area"]
    warn_edition(ctx, "IS 875 (Part 3):1987")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Design wind speed, pressure and force (IS 875 Part 3:1987)",
        version="1.0.0",
        summary="Design wind speed from the basic wind speed of India with the factors for risk, terrain and topography, the design wind pressure and the force on a surface or a whole building to IS 875 (Part 3):1987.",
        keywords=(
            "IS 875 Part 3",
            "Indian wind code",
            "design wind speed India",
            "risk coefficient k1",
            "terrain factor k2",
            "topography factor k3",
            "basic wind speed zone",
            "印度风荷载",
            "印度规范 IS 875",
            "设计风速",
            "风险系数 k1",
        ),
        inputs=(
            Param(
                "basic_wind_speed",
                "Basic wind speed of the zone in m/s, from the map in Figure 1 of the code.",
                kind="choice",
                choices=("33", "39", "44", "47", "50", "55"),
            ),
            Param(
                "terrain_factor",
                "Factor for terrain category, height and size class, from Table 2 of the code.",
                symbol="k_2",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            Param(
                "topography_factor",
                "Factor for hills, ridges and cliffs, from Appendix C of the code.",
                symbol="k_3",
                default=1.0,
                default_reason="Upwind slope of 3 degrees or less.",
                hard_min=1.0,
                hard_max=1.36,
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
            Output("design_pressure", "Design wind pressure.", "kN/m^2", "p_z"),
            Output("risk_coefficient", "Risk coefficient used.", "1", "k_1"),
            Output("net_pressure", "Net pressure on the surface, positive towards it.", "kN/m^2", "p_n"),
            Output("surface_force", "Force on the surface, positive towards it.", "kN", "F_s"),
            Output("total_force", "Force on the whole building or strip.", "kN", "F"),
        ),
        formulas=(
            "V_z = V_b k_1 k_2 k_3 (× 1.15 offshore)",
            "p_z = 0.6 V_z² (N/m²)",
            "k_1 = [A − B ln(−ln(1 − P_N) / N)] / (A + 4 B)",
            "p_n = (C_pe − C_pi) p_z, F_s = p_n A, F = C_f p_z A",
        ),
        assumptions=(
            "The speed up to 10 m above ground is taken as constant.",
            "For N = 50 years and P_N = 0.63 the coefficient is 1.0.",
        ),
        limitations=(
            "The code has a later edition with other factors; the values here are those of 1987.",
            "The wind map, Table 2 and the tables of pressure and force coefficients are not included.",
            "Slender structures also need the gust factor method and a check for vortex shedding (section 7 and 8 of the code).",
        ),
        sources=(
            indian(
                "IS 875 (Part 3):1987, Code of practice for design loads (other than earthquake) for buildings and structures, Part 3 Wind loads",
                "5.3, 5.3.1, 5.3.3, 5.4, 5.5, 6.2.1, 6.3, Table 1 with its note",
                "Design wind speed, risk coefficient with A and B, wind pressure 0.6 V², offshore factor 1.15 and forces.",
            ),
        ),
        related=(
            "mechanical/L-4001",
            "mechanical/L-4307",
        ),
        formula=_formula,
    )
)
