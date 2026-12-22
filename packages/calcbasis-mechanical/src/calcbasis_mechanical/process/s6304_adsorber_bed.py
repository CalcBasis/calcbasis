"""mechanical/S-6304 — size of an adsorber or dryer bed."""

from __future__ import annotations

import math

from calcbasis import Calculation, Check, Output, Param, register

from ._common import MECHANICS, positive, upright_diameter

CALC_ID = "mechanical/S-6304"


def _formula(v, ctx):
    load = v["fluid_flow"] * (v["inlet_content"] - v["outlet_content"]) / 1000.0
    hours = v["adsorption_time"]
    if v["bed_diameter"] is None:
        d = upright_diameter(v["fluid_flow"] / 3600.0, v["velocity"])
    else:
        d = v["bed_diameter"] / 1000.0
    area = math.pi * d**2 / 4.0
    speed = v["fluid_flow"] / 3600.0 / area
    used = load * hours / v["capacity"]
    used_height = used / v["bulk_density"] / area
    height = used_height + v["unused_length"] / 1000.0
    mass = height * area * v["bulk_density"]
    out = {
        "bed_diameter_used": d * 1000.0,
        "bed_height": height * 1000.0,
        "bed_mass": mass,
        "removed": load,
        "velocity_used": speed,
        "used_share": used / mass,
        "contact_time": height / speed,
        "slenderness": height / d,
    }
    if v["regeneration_time"] is not None:
        out["beds"] = 1 + math.ceil(v["regeneration_time"] / hours * (1.0 - 1e-12))
    if height < d:
        ctx.warn("flat_bed", "The bed is lower than it is wide; the flow then spreads badly.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Adsorber or dryer bed size and cycle",
        version="1.0.0",
        summary=(
            "Diameter, height and mass of a bed of molecular sieve, silica gel or activated carbon that takes a "
            "substance out of a gas or liquid for a given time. From a mass balance with the useful capacity and "
            "the length of unused bed, with the number of beds for the cycle."
        ),
        keywords=(
            "adsorber sizing",
            "molecular sieve dryer",
            "desiccant bed sizing",
            "gas dehydration bed",
            "length of unused bed",
            "silica gel dryer",
            "adsorption cycle time",
            "吸附器",
            "分子筛干燥器",
            "吸附塔床层高度",
            "干燥剂用量",
            "再生周期",
            "硅胶干燥",
        ),
        inputs=(
            positive("fluid_flow", "Flow of gas or liquid at the pressure and temperature of the bed.", "m**3/h", "Q"),
            positive(
                "inlet_content", "Content of the substance at the inlet, at the same conditions.", "g/m**3", "c_1"
            ),
            Param(
                "outlet_content",
                "Content at the outlet.",
                unit="g/m**3",
                symbol="c_2",
                required=False,
                default=0.0,
                default_reason="nearly all is taken out",
                hard_min=0.0,
            ),
            positive("adsorption_time", "Time on stream until the bed is switched.", "h", "t_a"),
            positive(
                "capacity",
                "Useful capacity: mass taken up per mass of adsorbent, after ageing, minus what stays after regeneration.",
                "kg/kg",
                "q_u",
                hard_max=2.0,
            ),
            positive("bulk_density", "Bulk density of the adsorbent.", "kg/m**3", "ρ_b"),
            positive(
                "velocity",
                "Velocity over the empty cross-section. Not used if the diameter is given.",
                "m/s",
                "u_g",
                required=False,
            ),
            positive("bed_diameter", "Diameter of the bed. Replaces the velocity.", "mm", "D_g", required=False),
            Param(
                "unused_length",
                "Length of unused bed: half the mass transfer zone, from the maker or a breakthrough test.",
                unit="mm",
                symbol="L_u",
                required=False,
                default=0.0,
                default_reason="not counted; add it",
                hard_min=0.0,
            ),
            positive(
                "regeneration_time",
                "Time for heating, cooling and switching, for the number of beds.",
                "h",
                "t_r",
                required=False,
            ),
        ),
        checks=(
            Check(
                "content_falls",
                "hard",
                "The outlet content must be below the inlet content",
                lambda v: v["outlet_content"] < v["inlet_content"],
                hint="Check whether the two contents were swapped.",
            ),
            Check(
                "size_given",
                "hard",
                "Give velocity or bed_diameter",
                lambda v: v["velocity"] is not None or v["bed_diameter"] is not None,
                hint="One of the two sets the diameter of the bed.",
            ),
        ),
        outputs=(
            Output("bed_height", "Height of the bed.", "mm", "H"),
            Output("bed_diameter_used", "Diameter of the bed.", "mm", "D"),
            Output("bed_mass", "Mass of adsorbent in one bed.", "kg", "M"),
            Output("removed", "Substance taken out.", "kg/h", "W"),
            Output("velocity_used", "Velocity over the empty cross-section.", "m/s", "u"),
            Output("used_share", "Share of the bed that is loaded when it is switched.", "1", "x_b"),
            Output("contact_time", "Bed volume over flow.", "s", "t_c"),
            Output("slenderness", "Height over diameter.", "1", "x_H"),
            Output("beds", "Beds so that one is always on stream.", "1", "n_b"),
        ),
        formulas=(
            "W = Q·(c_1 − c_2)",
            "D = √[4·Q/(π·u_g)], or D = D_g, u = 4·Q/(π·D²)",
            "H = W·t_a/(q_u·ρ_b)·4/(π·D²) + L_u",
            "M = ρ_b·H·π·D²/4, x_b = W·t_a/(q_u·M)",
            "t_c = H/u, x_H = H/D",
            "n_b = 1 + t_r/t_a, rounded up",
        ),
        assumptions=(
            ("The loaded part of the bed moves with a sharp front; what lags behind is counted in the unused length."),
            ("Constant flow and content during the cycle."),
        ),
        limitations=(
            (
                "Take the capacity at the temperature and partial pressure of the bed; water displaces most other "
                "substances."
            ),
            (
                "Check the pressure loss with mechanical/S-6301. In upward flow the bed must not lift "
                "(mechanical/S-6302)."
            ),
            ("Heat of adsorption warms rich gases and lowers the capacity."),
        ),
        sources=(MECHANICS,),
        related=(
            "mechanical/S-6301",
            "mechanical/S-6306",
            "mechanical/S-6302",
        ),
        formula=_formula,
    )
)
