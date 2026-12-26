"""mechanical/N-1105 — body area and the heat a person gives off."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_METABOLIC, vapor_pressure

CALC_ID = "mechanical/N-1105"


def _formula(v, ctx):
    area = 0.202 * v["mass"] ** 0.425 * v["height"] ** 0.725
    met = v["activity"] * 58.2 * area
    body, air, speed = v["body_temperature"], v["air_temperature"], v["air_velocity"]
    p_air = v["relative_humidity"] * vapor_pressure(air)
    p_body = vapor_pressure(body)
    conv = 14.8 * speed**0.5 * (body - air)
    rad = 11.603 * (body - v["surface_temperature"])
    evap = 181.76 * speed**0.4 * (p_body - p_air)
    skin = conv + rad + evap
    if evap < 0.0:
        ctx.warn("condensing", "The air holds more water than the skin can give off. The evaporation is negative.")
    if abs(met - skin) > 0.25 * met:
        ctx.warn(
            "not_neutral", "The heat made and the heat lost are more than a quarter apart. The body is not neutral."
        )
    return {
        "area": area,
        "clothed_area": area * v["clothing_area_factor"],
        "metabolic_rate": met,
        "metabolic_flux": v["activity"] * 58.2,
        "convection": conv,
        "radiation": rad,
        "evaporation": evap,
        "skin_loss": skin,
        "sensible": conv + rad,
        "storage": met - skin,
        "vapour_pressure": p_air,
        "body_vapour_pressure": p_body,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Body area, metabolic heat and the heat a person loses to a room",
        version="1.0.0",
        summary=(
            "Surface area of a human body by the Du Bois equation, the heat it makes at a given activity in met, "
            "and the heat it loses by convection, radiation and evaporation after Belding and Hatch, with the "
            "heat left over."
        ),
        keywords=(
            "Du Bois body surface area",
            "metabolic rate met",
            "heat a person gives off",
            "Belding and Hatch",
            "sensible and latent heat of a person",
            "body heat balance",
            "人体表面积",
            "代谢率",
            "met",
            "人体散热量",
            "人体热平衡",
            "杜波依斯公式",
        ),
        inputs=(
            Param(
                "mass",
                "Mass of the person.",
                unit="kg",
                symbol="m",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=300.0,
            ),
            Param(
                "height",
                "Height of the person.",
                unit="m",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.5,
            ),
            Param(
                "activity",
                "Activity in met. 1 met is 58.2 W per m² of body area: 0.7 sleeping, 1.0 seated quiet, 1.2 standing, 1.6 teaching or cooking, 2.0 walking at 0.89 m/s, 3.8 walking at 1.79 m/s.",
                unit="1",
                symbol="M",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10.0,
                default=1.0,
                default_reason="a person seated and quiet",
            ),
            Param(
                "air_temperature",
                "Temperature of the air around the person.",
                unit="degC",
                symbol="t",
                hard_min=-20.0,
                hard_max=60.0,
            ),
            Param(
                "surface_temperature",
                "Mean temperature of the surfaces that the person sees, for the radiation.",
                unit="degC",
                symbol="t_s",
                hard_min=-20.0,
                hard_max=60.0,
            ),
            Param(
                "body_temperature",
                "Mean temperature of the surface of the body. About 33 °C for a person at rest and comfortable.",
                unit="degC",
                symbol="t_b",
                hard_min=20.0,
                hard_max=42.0,
                default=33.0,
                default_reason="usual mean skin temperature",
            ),
            Param(
                "air_velocity",
                "Velocity of the air over the person.",
                unit="m/s",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10.0,
                default=0.15,
                default_reason="still air of a room",
            ),
            Param(
                "relative_humidity",
                "Relative humidity of the air. Between 0 and 1, or in percent with the unit %.",
                symbol="φ",
                hard_min=0.0,
                hard_max=1.0,
                default=0.5,
                default_reason="middle of the comfortable range",
            ),
            Param(
                "clothing_area_factor",
                "Area with clothes over the area without, for the clothed area. 1.0 for a naked body, about 1.1 to 1.3 with clothes.",
                unit="1",
                symbol="f_cl",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.6,
                default=1.0,
                default_reason="the Du Bois area is for a naked body",
            ),
        ),
        outputs=(
            Output("area", "Surface area of the naked body (Du Bois).", "m**2", "A_Du"),
            Output("clothed_area", "Area with the clothing factor.", "m**2", "A_cl"),
            Output("metabolic_rate", "Heat made inside the body.", "W", "M"),
            Output("metabolic_flux", "Heat made per m² of body area.", "W/m**2", "M_A"),
            Output(
                "convection",
                "Heat the skin loses by convection. Negative when the air is warmer than the skin.",
                "W",
                "Q_c",
            ),
            Output(
                "radiation",
                "Heat the skin loses by radiation. Negative when the surfaces are warmer than the skin.",
                "W",
                "Q_r",
            ),
            Output("evaporation", "Heat the skin loses by evaporation of sweat and by diffusion.", "W", "Q_e"),
            Output("skin_loss", "Heat the skin loses in all.", "W", "Q_sk"),
            Output("sensible", "Sensible part: convection and radiation.", "W", "Q_sen"),
            Output(
                "storage", "Heat left over, which is stored in the body. Zero at the neutral condition.", "W", "Q_st"
            ),
            Output("vapour_pressure", "Partial pressure of the water vapour in the air.", "kPa", "p_v"),
            Output(
                "body_vapour_pressure",
                "Saturation pressure of water at the temperature of the body surface.",
                "kPa",
                "p_sb",
            ),
        ),
        formulas=(
            "A_Du = 0.202·m^0.425·h^0.725",
            "M = (activity in met)·58.2·A_Du",
            "Q_c = 14.8·V^0.5·(t_b − t)",
            "Q_r = 11.603·(t_b − t_s)",
            "Q_e = 181.76·V^0.4·(p_sb − p_v)",
            "Q_sk = Q_c + Q_r + Q_e",
            "Q_st = M − Q_sk",
        ),
        assumptions=(
            (
                "The thermal efficiency of the activity is zero, so all of the metabolism becomes heat, as equation "
                "29.2 assumes."
            ),
            ("The skin is wholly wet, which is what the expression of Belding and Hatch for the evaporation assumes."),
            "The heat of respiration is not in the balance. The lecture names it but gives no expression for it.",
        ),
        limitations=(
            (
                "The three expressions of Belding and Hatch give watts for the naked body of an average adult, not "
                "watts per m². For a body far from that size they are only a guide."
            ),
            (
                "The evaporation is the most the skin can give off at this air state. A person who does not sweat "
                "that much loses less and stores more."
            ),
            (
                "The clothing only enters through the area that is reported. The resistance of the clothes is not in "
                "the heat transfer; for that use mechanical/N-1101."
            ),
            "The lecture prints the number (29.5) twice, on the skin equations and on the respiration equation.",
        ),
        sources=(NPTEL_METABOLIC,),
        related=(
            "mechanical/N-1101",
            "mechanical/N-1104",
            "mechanical/N-1110",
            "mechanical/N-2104",
        ),
        formula=_formula,
    )
)
