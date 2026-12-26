"""mechanical/X-4005 — flooding of structured and sandwich packings by the Wallis plot."""

from __future__ import annotations

import math

from calcbasis import Calculation, Check, Output, Param, Source, register

from ._common import inner_fraction, positive

CALC_ID = "mechanical/X-4005"
G = 9.80665
# b_1, b_2, m_1, m_2
CONSTANTS = {"structured": (0.967, -0.044, 1.004, -0.036), "sandwich": (1.544, -0.127, 3.396, -0.185)}

WALLIS = Source(
    title=(
        "Application of the Wallis plot for the determination of the loading limits of structured packings and "
        "sandwich packings"
    ),
    publisher="O. Yildirim, S. Flechsig, U. Brinkmann, E. Y. Kenig, Chemical Engineering Transactions 45, 1165-1170",
    year=2015,
    license_status="method_cited",
    section="Eqs. 1 to 5 and Table 3",
    url="https://www.aidic.it/cet/15/45/195.pdf",
    note="doi:10.3303/CET1545195. Eq. 5 is printed with the wrong sign of the liquid term; Eq. 1 and the lines of "
    "Fig. 5 show that it lowers the gas load. Results were compared with Fig. 5.",
)


def _formula(v, ctx):
    rg, rl = v["gas_density"], v["liquid_density"]
    gas, liquid, void = v["gas_flow"] / 3600.0 / rg, v["liquid_flow"] / 3600.0 / rl, v["void_share"]
    size = 4.0 * void / v["packing_area"]
    bond = rl * size**2 * G / (v["surface_tension"] / 1000.0)
    b1, b2, m1, m2 = CONSTANTS[v["packing_type"]]
    ordinate = b1 * math.cos(math.radians(v["channel_angle"])) * (G * size) ** 0.25 * bond**b2
    slope = m1 * bond**m2
    # roots of the capacity factors of 1 m² of column
    up = math.sqrt(gas / void * math.sqrt(rg / (rl - rg)))
    down = math.sqrt(liquid / void * math.sqrt(rl / (rl - rg)))
    flooded = ((up + slope * down) / ordinate) ** 2
    if v["column_diameter"] is None:
        area, share = flooded / v["flooding_share"], v["flooding_share"]
    else:
        area = math.pi / 4.0 * v["column_diameter"] ** 2
        share = flooded / area
    if share >= 1.0:
        ctx.warn("flooded", "The packing floods at these flows: take a wider column or a coarser packing.")
    elif share > 0.85:
        ctx.warn("near_flooding", "Close to flooding: the prediction itself is not more accurate than that.")
    low, high = (125.0, 250.0) if v["packing_type"] == "sandwich" else (125.0, 750.0)
    if not low <= v["packing_area"] <= high:
        ctx.warn("packing_range", f"The measurements behind the constants cover {low:g} to {high:g} m²/m³.")
    wet = 3600.0 * liquid / area
    # gas that floods the column at the same liquid flow
    rest = ordinate - slope * down / math.sqrt(area)
    out = {
        "diameter": math.sqrt(4.0 * area / math.pi),
        "flooding_diameter": math.sqrt(4.0 * flooded / math.pi),
        "flooding_approach": 100.0 * share,
        "gas_velocity": gas / area,
        "f_factor": gas / area * math.sqrt(rg),
        "flooding_f_factor": gas / flooded * math.sqrt(rg),
        "liquid_load": wet,
        "gas_capacity": up / math.sqrt(area),
        "liquid_capacity": down / math.sqrt(area),
        "bond_number": bond,
        "ordinate": ordinate,
        "slope": slope,
        "hydraulic_diameter": 1000.0 * size,
    }
    if rest > 0.0:
        out["flooding_f_same_liquid"] = rest**2 * void * math.sqrt(rl - rg)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flooding of structured packings and sandwich packings from the Wallis plot: diameter or approach",
        version="1.0.0",
        summary=(
            "Gas load at which a structured packing floods, from surface, void share and channel angle alone. "
            "Gives the diameter for a wanted distance from flooding, or how near a given column is to it."
        ),
        keywords=(
            "Wallis plot",
            "structured packing flooding",
            "sandwich packing capacity",
            "structured packing column diameter",
            "capacity factor flooding",
            "corrugated sheet packing flooding",
            "规整填料 液泛",
            "规整填料塔 塔径",
            "Wallis 图",
            "夹层填料 液泛",
            "波纹填料 液泛气速",
        ),
        inputs=(
            Param(
                "packing_type",
                "Kind of packing: structured, or sandwich of hold-up and de-entrainment layers.",
                kind="choice",
                choices=tuple(CONSTANTS),
                default="structured",
                default_reason="the usual kind",
            ),
            positive("gas_flow", "Gas flow.", "kg/h", "m_G"),
            Param("liquid_flow", "Liquid flow.", unit="kg/h", symbol="m_L", hard_min=0.0),
            positive("gas_density", "Density of the gas.", "kg/m**3", "ρ_G"),
            positive("liquid_density", "Density of the liquid.", "kg/m**3", "ρ_L"),
            positive("surface_tension", "Surface tension of the liquid.", "mN/m", "σ_L"),
            Param(
                "packing_area",
                "Surface of the packing per volume; for a sandwich packing that of the de-entrainment layer.",
                unit="m**2/m**3",
                symbol="a",
                hard_min=30.0,
                hard_max=2000.0,
            ),
            inner_fraction("void_share", "Void share of the packing.", "ε", default=0.97, default_reason="thin sheets"),
            Param(
                "channel_angle",
                "Angle of the channels to the vertical: 45° for types Y, 30° for types X.",
                unit="deg",
                symbol="α",
                hard_min=0.0,
                hard_max=75.0,
                default=45.0,
                default_reason="the usual type",
            ),
            positive("column_diameter", "Inside diameter, if it is given.", "m", "D_g", hard_max=30.0, required=False),
            Param(
                "flooding_share",
                "Wanted flows over those at flooding, at the same ratio of liquid to gas. Used without a diameter.",
                unit="1",
                symbol="x_f",
                hard_min=0.1,
                hard_max=1.0,
                default=0.75,
                default_reason="assumed",
            ),
        ),
        checks=(
            Check(
                "liquid_heavier",
                "hard",
                "The liquid must be denser than the gas",
                lambda v: v["liquid_density"] > v["gas_density"],
                hint="Check whether the two densities were swapped.",
            ),
        ),
        outputs=(
            Output("diameter", "Inside diameter of the column.", "m", "D"),
            Output("flooding_diameter", "Diameter at which these flows flood the packing.", "m", "D_f"),
            Output("flooding_approach", "Flows over those at flooding, at the same ratio.", "%", "x_u"),
            Output("gas_velocity", "Gas velocity over the empty column.", "m/s", "u_G"),
            Output("f_factor", "F-factor of the gas.", "kg**0.5/(m**0.5*s)", "F_s"),
            Output(
                "flooding_f_factor",
                "F-factor at flooding, liquid rising with the gas.",
                "kg**0.5/(m**0.5*s)",
                "F_f",
            ),
            Output(
                "flooding_f_same_liquid",
                "F-factor at flooding with the liquid flow kept.",
                "kg**0.5/(m**0.5*s)",
                "F_L",
            ),
            Output("liquid_load", "Liquid load of the cross-section.", "m**3/(m**2*h)", "w_L"),
            Output("gas_capacity", "Root of the capacity factor of the gas.", "m**0.5/s**0.5", "Y"),
            Output("liquid_capacity", "Root of the capacity factor of the liquid.", "m**0.5/s**0.5", "X"),
            Output("ordinate", "Root of the gas capacity factor at flooding without liquid.", "m**0.5/s**0.5", "b"),
            Output("slope", "Slope of the flooding line.", "1", "m"),
            Output("bond_number", "Bond number.", "1", "Bo"),
            Output("hydraulic_diameter", "Hydraulic diameter of the packing.", "mm", "d_h"),
        ),
        formulas=(
            "Y² = u_G/ε·√[ρ_G/(ρ_L − ρ_G)], X² = u_L/ε·√[ρ_L/(ρ_L − ρ_G)]",
            "d_h = 4·ε/a, Bo = ρ_L·g·d_h²/σ_L",
            "Y_f = b − m·X_f, b = b_1·cos(α)·(g·d_h)^0.25·Bo^b_2, m = m_1·Bo^m_2",
            "structured: b_1 = 0.967, b_2 = −0.044, m_1 = 1.004, m_2 = −0.036",
            "sandwich: b_1 = 1.544, b_2 = −0.127, m_1 = 3.396, m_2 = −0.185",
            "x_u = [(Y + m·X)/b]², D = D_f/√x_f",
        ),
        assumptions=(
            "Flooding is the gas load at a pressure loss of 12 mbar/m, as in the source.",
            "The hydraulic diameter is taken as 4·ε/a, since the source does not define it.",
        ),
        limitations=(
            (
                "The constants come from air and water in columns of 0.5 to 1.45 m, with 125 to 750 m²/m³ and angles of "
                "30 and 45°. Other liquids rest on the Bond number alone."
            ),
            "Sheets with bent ends (high capacity types) and gauze packings carry other loads.",
            "Sandwich packings need the angle and surface of their de-entrainment layer.",
            "Compare with the curves of the maker before you fix the diameter.",
        ),
        sources=(WALLIS,),
        related=(
            "mechanical/X-4002",
            "mechanical/X-4009",
            "mechanical/X-4011",
            "mechanical/X-4003",
        ),
        formula=_formula,
    )
)
