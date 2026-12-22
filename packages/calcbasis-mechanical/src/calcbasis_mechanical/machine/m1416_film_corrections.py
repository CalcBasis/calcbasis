"""mechanical/M-1416 — oil film of a rolling contact with heating and starvation."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import need, optional

CALC_ID = "mechanical/M-1416"
HAMROCK = Source(
    title="Hamrock, B. J.: Fundamentals of Fluid Film Lubrication (NASA RP-1255)",
    publisher="NASA, 1991",
    license_status="public_domain",
    section="equations 22-26, 22-27, 22-29, 22-30, 23-21 and 23-22",
    url="https://ntrs.nasa.gov/api/citations/19910021217/downloads/19910021217.pdf",
    note="Starvation from numerical solutions for elliptical contacts with hard surfaces; the reduction by heat in the inlet is a "
    "fit to results for traction drives.",
)
THERMAL = (
    "max_pressure",
    "effective_modulus",
    "viscosity",
    "temperature_coefficient",
    "mean_speed",
    "oil_conductivity",
)
INLET = ("relative_radius", "contact_half_width", "inlet_distance")


def _formula(v, ctx):
    smallest, central = v["min_film"], v["central_film"]
    if central < smallest:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the central film of {central:g} µm is thinner than the smallest film of {smallest:g} µm.",
            hint="Take both from the same calculation, for example mechanical/M-1414.",
        )
    hot = any(v[n] is not None for n in THERMAL)
    starved = any(v[n] is not None for n in INLET)
    if not hot and not starved:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: neither the data for heating nor those for starvation are given.",
            hint=f"For heating give {', '.join(THERMAL)}; for starvation give {', '.join(INLET)}.",
        )
    out = {}
    heat = 1.0
    if hot:
        need(CALC_ID, v, "the effect of heat", *THERMAL)
        slip = v["slide_roll_ratio"]
        loading = v["viscosity"] * 1e-3 * v["temperature_coefficient"] * v["mean_speed"] ** 2 / v["oil_conductivity"]
        top = 1.0 - 13.2 * v["max_pressure"] / v["effective_modulus"] * loading**0.42
        if top <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: with a thermal loading of {loading:.3g} the fit gives no film at all.",
                hint="The fit does not cover such a high speed and pressure. Check the units of the oil data.",
            )
        heat = top / (1.0 + 0.213 * (1.0 + 2.23 * slip**0.83) * loading**0.64)
        out.update(thermal_factor=heat, thermal_loading=loading)
    lack, lack_central = 1.0, 1.0
    if starved:
        need(CALC_ID, v, "the effect of starvation", *INLET)
        radius, half = v["relative_radius"], v["contact_half_width"]
        inlet = v["inlet_distance"] / half
        if inlet <= 1.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the oil starts at the edge of the contact or inside it.",
                hint="inlet_distance is measured from the middle of the contact and has to be larger than contact_half_width.",
            )
        size = (radius / half) ** 2
        flooded = 1.0 + 3.06 * (size * central * heat * 1e-3 / radius) ** 0.58
        flooded_least = 1.0 + 3.34 * (size * smallest * heat * 1e-3 / radius) ** 0.56
        if inlet < flooded:
            lack_central = ((inlet - 1.0) / (flooded - 1.0)) ** 0.29
        if inlet < flooded_least:
            lack = ((inlet - 1.0) / (flooded_least - 1.0)) ** 0.25
        out.update(
            starvation_factor=lack,
            central_starvation_factor=lack_central,
            inlet_ratio=inlet,
            flooded_inlet_ratio=max(flooded, flooded_least),
            flooded_inlet_distance=max(flooded, flooded_least) * half,
        )
        if lack < 1.0:
            ctx.warn(
                "starved", "The contact is starved: the oil in front of it reaches less far than a full film needs."
            )
    out["corrected_min_film"] = smallest * heat * lack
    out["corrected_central_film"] = central * heat * lack_central
    out["film_share"] = 100.0 * heat * lack
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Oil film with heating and starvation",
        version="1.0.0",
        summary="Reduction of an elastohydrodynamic oil film by the heat in the inlet at high speed and by too little oil in front of "
        "the contact, and the oil needed for a full film.",
        keywords=(
            "starved lubrication",
            "EHL starvation",
            "thermal reduction factor",
            "inlet shear heating",
            "film thickness reduction",
            "乏油",
            "乏油润滑",
            "弹流热修正",
            "入口剪切发热",
            "膜厚修正",
        ),
        inputs=(
            positive(
                "min_film", "Smallest film without these effects, for example from mechanical/M-1414.", "um", "h_min"
            ),
            positive("central_film", "Film in the middle of the contact without these effects.", "um", "h_c"),
            optional("max_pressure", "Largest Hertz pressure of the contact.", "MPa", "p_H"),
            optional("effective_modulus", "Effective modulus E' of the pair, as in mechanical/M-1414.", "MPa", "E'"),
            optional("viscosity", "Dynamic viscosity of the oil at the temperature of the inlet.", "mPa*s", "η_0"),
            optional(
                "temperature_coefficient",
                "Share by which the viscosity falls per kelvin: −(dη/dt)/η.",
                "1/K",
                "β",
            ),
            optional("mean_speed", "Mean speed of the two surfaces, (u_1 + u_2)/2.", "m/s", "u"),
            optional("oil_conductivity", "Thermal conductivity of the oil.", "W/(m*K)", "K_f"),
            Param(
                "slide_roll_ratio",
                "Difference of the two surface speeds over their mean.",
                symbol="A_c",
                default=0.0,
                default_reason="pure rolling",
                hard_min=0.0,
                hard_max=2.0,
                range_reason="2 means that one surface stands still",
            ),
            optional("relative_radius", "Relative radius of the surfaces in the direction of motion.", "mm", "R_x"),
            optional("contact_half_width", "Half axis of the contact ellipse in the direction of motion.", "mm", "b"),
            optional(
                "inlet_distance", "Distance from the middle of the contact to where the oil fills the gap.", "mm", "x_i"
            ),
        ),
        outputs=(
            Output("corrected_min_film", "Smallest film with the given effects.", "um", "h_min,r"),
            Output("corrected_central_film", "Film in the middle with the given effects.", "um", "h_c,r"),
            Output("film_share", "Smallest film over that without these effects.", "percent", "p"),
            Output("thermal_factor", "Factor for the heat in the inlet.", "1", "C_t"),
            Output("starvation_factor", "Factor for starvation of the smallest film.", "1", "C_s"),
            Output("central_starvation_factor", "Factor for starvation of the central film.", "1", "C_sc"),
            Output("inlet_ratio", "Inlet distance over half axis.", "1", "m"),
            Output("flooded_inlet_ratio", "Inlet ratio from which the film is full.", "1", "m_f"),
            Output("flooded_inlet_distance", "Inlet distance from which the film is full.", "mm", "x_f"),
            Output("thermal_loading", "Dimensionless thermal loading.", "1", "L"),
        ),
        formulas=(
            "L = β·η_0·u²/K_f",
            "C_t = [1 − 13.2·(p_H/E')·L^0.42]/[1 + 0.213·(1 + 2.23·A_c^0.83)·L^0.64]",
            "m = x_i/b, m_c = 1 + 3.06·[(R_x/b)²·C_t·h_c/R_x]^0.58",
            "m_m = 1 + 3.34·[(R_x/b)²·C_t·h_min/R_x]^0.56, m_f = max(m_c, m_m), x_f = m_f·b",
            "C_sc = [(m − 1)/(m_c − 1)]^0.29 ≤ 1, C_s = [(m − 1)/(m_m − 1)]^0.25 ≤ 1",
            "h_c,r = C_t·C_sc·h_c, h_min,r = C_t·C_s·h_min, p = C_t·C_s",
        ),
        assumptions=(
            "Hard surfaces such as steel, with a film from the elastohydrodynamic formulas.",
            "With both effects the film after heating decides how much oil the inlet needs; this combination is an assumption made "
            "here.",
        ),
        limitations=(
            "The starvation fit comes from cases with an inlet ratio above about 1.2.",
            "How far the oil reaches in front of the contact has to be known or estimated; it depends on the oil supply.",
            "The oil gets thinner by heat, but the bulk temperature of the parts rises too; use the viscosity at that temperature.",
        ),
        sources=(HAMROCK,),
        related=("mechanical/M-1413", "mechanical/M-1414", "mechanical/M-1415"),
        formula=_formula,
    )
)
