"""mechanical/H-9202 — sonic, entrainment and boiling limits of a heat pipe."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import positive, scope_error, temperature
from ._heatpipe import LATENT, SURFACE_TENSION, VAPOR_DENSITY, VAPOR_DIAMETER, WICK_THICKNESS, handbook

CALC_ID = "mechanical/H-9202"


LIMITS = handbook(
    "Sections 3.1.7, 3.1.8 and 3.2.1, equations 3-23 to 3-29",
    "Read for the entrainment limit at a Weber number of 1, the sonic limit from the state at the start of the "
    "evaporator, the superheat that starts boiling and the size of the hollows.",
)


def _formula(v, ctx):
    core, wick = v["vapor_diameter"] / 1000.0, (v["vapor_diameter"] + 2.0 * v["wick_thickness"]) / 1000.0
    latent, density, tension = v["latent_heat"] * 1000.0, v["vapor_density"], v["surface_tension"] / 1000.0
    kelvin, length, area = v["vapor_temperature"] + 273.15, v["evaporator_length"] / 1000.0, math.pi / 4.0 * core**2
    if kelvin <= 0.0:
        raise scope_error(CALC_ID, "the vapour is at absolute zero.", "Check the temperature.")
    sound = math.sqrt(v["heat_ratio"] * 8.314462618 / (v["molar_mass"] / 1000.0) * kelvin)
    pull = 2.0 * tension / (v["nucleation_radius"] * 1e-6)
    if pull <= v["capillary_head"]:
        raise scope_error(
            CALC_ID,
            "a hollow of this size would fill with vapour without any heat.",
            "nucleation_radius can be at most the pore radius of the wick.",
        )
    superheat = kelvin / (latent * density) * (pull - v["capillary_head"])
    limits = {
        "sonic": area * latent * density * sound / math.sqrt(2.0 * (v["heat_ratio"] + 1.0)),
        "entrainment": area * latent * math.sqrt(density * tension / (v["entrainment_length"] / 1000.0)),
        "boiling": 2.0 * math.pi * length * v["wick_conductivity"] * superheat / math.log(wick / core),
    }
    out = {f"{name}_limit": value for name, value in limits.items()}
    if v["capillary_limit"] is not None:
        limits["capillary"] = v["capillary_limit"]
    first = min(limits, key=limits.__getitem__)
    out |= {
        "governing": 1.0 + ("sonic", "entrainment", "boiling", "capillary").index(first),
        "least_limit": limits[first],
        "sound_speed": sound,
        "critical_superheat": superheat,
        "boiling_flux": out["boiling_limit"] / (math.pi * wick * length),
    }
    if v["heat"] is not None:
        out["load_ratio"] = v["heat"] / limits[first]
        if v["heat"] > limits[first]:
            ctx.warn("limit_exceeded", f"The heat to carry is above the {first} limit.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat pipe: sonic, entrainment and boiling limits",
        version="1.0.0",
        summary=(
            "Heat at which the vapour of a heat pipe chokes, tears liquid from the wick, or boils in the wick of "
            "the evaporator, and which of these comes first, next to the capillary limit."
        ),
        keywords=(
            "heat pipe sonic limit",
            "heat pipe entrainment limit",
            "heat pipe boiling limit",
            "heat pipe operating limits",
            "wick boiling superheat",
            "Weber number entrainment",
            "热管声速极限",
            "热管携带极限",
            "热管沸腾极限",
            "热管工作极限",
            "吸液芯沸腾",
            "热管传热极限",
        ),
        inputs=(
            VAPOR_DIAMETER,
            WICK_THICKNESS,
            positive("evaporator_length", "Length of the evaporator.", "mm", "L_e"),
            temperature("vapor_temperature", "Temperature of the vapour at the closed end of the evaporator.", "t_v"),
            VAPOR_DENSITY,
            LATENT,
            SURFACE_TENSION,
            positive("molar_mass", "Molar mass of the working fluid.", "g/mol", "M"),
            Param(
                "heat_ratio",
                "Ratio of the specific heats of the vapour: 1.67 for metal vapours, about 1.33 for water and ammonia.",
                unit="1",
                symbol="γ",
                hard_min=1.0,
                hard_min_exclusive=True,
                hard_max=1.67,
            ),
            positive(
                "entrainment_length",
                "Length that rules the tearing of liquid: the wire diameter of a screen, the width of a groove.",
                "mm",
                "z",
            ),
            positive(
                "wick_conductivity",
                "Effective conductivity of the full wick, from mechanical/H-9203 or a test.",
                "W/(m*K)",
                "k_e",
            ),
            positive(
                "nucleation_radius",
                "Radius of the largest hollow at the wall in which a bubble starts: 2.5 µm to 25 µm on smooth walls, at most the pore radius.",
                "um",
                "r_n",
            ),
            Param(
                "capillary_head",
                "Capillary head in use at the evaporator, the sum of all losses.",
                unit="Pa",
                symbol="p_u",
                hard_min=0.0,
            ),
            positive(
                "capillary_limit", "Capillary limit, from mechanical/H-9201, to compare.", "W", "Q_c", required=False
            ),
            positive("heat", "Heat to carry, to compare.", "W", "Q", required=False),
        ),
        outputs=(
            Output(
                "governing",
                "Limit that is reached first: 1 = sonic, 2 = entrainment, 3 = boiling, 4 = capillary.",
                "1",
                "n",
            ),
            Output("least_limit", "Heat at that limit.", "W", "Q_m"),
            Output("sonic_limit", "Sonic limit.", "W", "Q_s"),
            Output("entrainment_limit", "Entrainment limit.", "W", "Q_t"),
            Output("boiling_limit", "Boiling limit.", "W", "Q_b"),
            Output("sound_speed", "Speed of sound in the vapour.", "m/s", "c_v"),
            Output("critical_superheat", "Temperature drop over the wick at which it starts to boil.", "K", "ΔT_b"),
            Output(
                "boiling_flux", "Heat flux at the inner wall of the evaporator at the boiling limit.", "W/m**2", "q_b"
            ),
            Output("load_ratio", "Heat to carry over the least limit.", "1", "x"),
        ),
        formulas=(
            "c_v = (γ·R·T_v/M)^0.5, A_v = π·D_v²/4",
            "Q_s = A_v·λ·ρ_v·c_v/(2·(γ + 1))^0.5",
            "Q_t = A_v·λ·(ρ_v·σ/z)^0.5",
            "ΔT_b = T_v/(λ·ρ_v)·(2·σ/r_n − p_u)",
            "Q_b = 2·π·L_e·k_e·ΔT_b/ln(D_w/D_v), D_w = D_v + 2·t_w",
            "q_b = Q_b/(π·D_w·L_e)",
        ),
        assumptions=(
            "The vapour density is that at the closed end of the evaporator, where the pressure is highest.",
            "Liquid is torn off at a Weber number of 1 with the length z.",
            (
                "The wick passes its heat by conduction until bubbles start; gas in the hollows of the wall starts "
                "them early."
            ),
        ),
        limitations=(
            (
                "The length that rules entrainment is disputed: some take the opening of the screen in place of its "
                "wire; grooves that lie open to the vapour are the most sensitive."
            ),
            (
                "A clean pipe without gas stands far more superheat than given here: 4 K were measured in a pipe with "
                "ammonia where 0.2 K follow from a hollow of 2.5 µm."
            ),
            "Wicks that let bubbles escape, such as sintered metal, still work above the boiling limit.",
        ),
        sources=(LIMITS,),
        related=(
            "mechanical/H-9201",
            "mechanical/H-9203",
            "mechanical/H-9204",
        ),
        formula=_formula,
    )
)
