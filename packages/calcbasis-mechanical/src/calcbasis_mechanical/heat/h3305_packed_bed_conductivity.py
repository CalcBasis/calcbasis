"""mechanical/H-3305 — effective conductivity of a bed of particles."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import own, positive, scope_error, temperature
from ._packed import PARTICLE, VOID, bed_report
from ._radiation import ZERO, emissive_power, emissivity

CALC_ID = "mechanical/H-3305"


STILL = bed_report(
    "Section 3.1.4, table 3.1-4",
    "Read for the model of Imura and Takegoshi (1974). The table prints the first radiation term with the "
    "conductivity of the particle; by its unit and by the vacuum equation of the same table it has to be the diameter.",
)
FLOWING = bed_report(
    "Tables 2.3-2, 2.3-5 and 2.3-7",
    "Read for the equations of Yagi and Wakao (1959) for a bed with flow and for the coefficient at the wall, with "
    "the conductivities and mixing factors they measured.",
)
PARABOLA = own(
    "Mean temperature of a tube with a parabolic profile",
    "Derived: the mean lies D/(8·k) times the heat flux from the edge.",
)


def _still(v, radiation: float) -> tuple[float, float]:
    kp, kg, void, contact = v["solid_conductivity"], v["gas_conductivity"], v["void_fraction"], v["contact_share"]
    film = 0.3 * void**1.6 * (kp / kg) ** -0.044
    free = (void - film) / (1.0 - film)
    series = 1.0 / (kg / film + radiation) + (1.0 - film) / kp
    return free * (kg + radiation) + (1.0 - free - contact) / series + contact * kp, film


def _formula(v, ctx):
    d, kg = v["particle_diameter"] / 1000.0, v["gas_conductivity"]
    kelvin = v["bed_temperature"] + ZERO
    radiation = 4.0 * v["emissivity"] * emissive_power(v["bed_temperature"]) / kelvin * d if kelvin > 0.0 else 0.0
    still, film = _still(v, radiation)
    if v["solid_conductivity"] < kg:
        ctx.warn("poor_solid", "The particles conduct less than the gas; the model was made for the other case.")
    if d < 1e-4:
        ctx.warn(
            "fine_powder", "In powders finer than 0.1 mm the gas between the grains conducts less than given here."
        )
    re = v["reynolds"]
    whole = still + v["mixing_factor"] * v["prandtl"] * re * kg
    out = {
        "bed_conductivity": whole,
        "still_conductivity": still,
        "radiation_share": 1.0 - _still(v, 0.0)[0] / still,
        "film_share": film,
        "conductivity_ratio": still / kg,
    }
    if 20.0 <= re <= 800.0:
        out["wall_coefficient"] = wall = 0.18 * re**0.8 * kg / d
        if v["tube_diameter"] is not None:
            tube = v["tube_diameter"] / 1000.0
            if tube < 5.0 * d:
                raise scope_error(
                    CALC_ID, "the tube is narrower than five particles.", "Such a bed has no even conductivity."
                )
            out["overall"] = 1.0 / (1.0 / wall + tube / (8.0 * whole))
    elif v["tube_diameter"] is not None:
        raise scope_error(
            CALC_ID, f"the coefficient at the wall holds for Re from 20 to 800, not {re:.4g}.", "Leave out the tube."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bed of particles: effective conductivity and coefficient at the wall",
        version="1.0.0",
        summary=(
            "Thermal conductivity of a bed of balls or grains with gas in between, at rest and with gas flowing "
            "through, with contact and radiation, and the heat transfer coefficient between the bed and the wall "
            "of its vessel."
        ),
        keywords=(
            "effective thermal conductivity packed bed",
            "stagnant bed conductivity",
            "radial conductivity fixed bed reactor",
            "wall heat transfer coefficient packed bed",
            "conductivity of powder and granules",
            "pebble bed conductivity radiation",
            "固定床有效导热系数",
            "颗粒床导热系数",
            "填充床壁面换热系数",
            "散料导热系数",
            "球床导热 辐射",
        ),
        inputs=(
            PARTICLE,
            VOID,
            positive("solid_conductivity", "Thermal conductivity of the material of the particles.", "W/(m*K)", "k_p"),
            positive("gas_conductivity", "Thermal conductivity of the gas in the bed.", "W/(m*K)", "k_g"),
            temperature("bed_temperature", "Mean temperature of the bed, for the radiation.", "t_b"),
            emissivity("emissivity", "Emissivity of the particles.", "e"),
            Param(
                "contact_share",
                "Share of the area in which the particles touch; from the conductivity in vacuum if known.",
                unit="1",
                symbol="δ",
                hard_min=0.0,
                hard_max=0.1,
                default=0.0,
                default_reason="hard round particles touch at points",
            ),
            Param(
                "reynolds",
                "Reynolds number of the gas on the particle and the velocity in the empty vessel; 0 for gas at rest.",
                unit="1",
                symbol="Re",
                hard_min=0.0,
                hard_max=2000.0,
                default=0.0,
                default_reason="gas at rest",
            ),
            Param(
                "prandtl",
                "Prandtl number of the gas.",
                unit="1",
                symbol="Pr",
                hard_min=0.5,
                hard_max=1.5,
                default=0.7,
                default_reason="air and similar gases",
            ),
            Param(
                "mixing_factor",
                "Factor of the mixing across the flow.",
                unit="1",
                symbol="β_m",
                hard_min=0.0,
                hard_max=0.3,
                default=0.1,
                default_reason="tests gave 0.084 to 0.11 in tubes with 0.02 to 0.17 particle over tube diameter",
            ),
            positive(
                "tube_diameter",
                "Inside diameter of the tube, for the coefficient between the bed and the wall.",
                "mm",
                "D",
                required=False,
            ),
        ),
        outputs=(
            Output("bed_conductivity", "Effective conductivity of the bed across the flow.", "W/(m*K)", "k_e"),
            Output("still_conductivity", "The same with the gas at rest.", "W/(m*K)", "k_0"),
            Output("radiation_share", "Share of radiation in the conductivity at rest.", "1", "f_r"),
            Output("film_share", "Effective thickness of the gas film at the contacts over the diameter.", "1", "φ"),
            Output("conductivity_ratio", "Conductivity at rest over that of the gas.", "1", "k_x"),
            Output(
                "wall_coefficient", "Heat transfer coefficient at the wall, for Re from 20 to 800.", "W/(m**2*K)", "h_w"
            ),
            Output("overall", "Coefficient between the mean temperature of the bed and the wall.", "W/(m**2*K)", "U"),
        ),
        formulas=(
            "φ = 0.3·ε^1.6·(k_p/k_g)^(−0.044), ε_x = (ε − φ)/(1 − φ)",
            "h_r = 4·e·σ·T_b³",
            "k_0 = ε_x·(k_g + d_p·h_r) + (1 − ε_x − δ)/[1/(k_g/φ + d_p·h_r) + (1 − φ)/k_p] + δ·k_p",
            "k_x = k_0/k_g, f_r = 1 − k_0(h_r = 0)/k_0",
            "k_e = k_0 + β_m·Pr·Re·k_g",
            "h_w = 0.18·Re^0.8·k_g/d_p",
            "1/U = 1/h_w + D/(8·k_e)",
        ),
        assumptions=(
            (
                "Round particles of one size at random, with gas near atmospheric pressure or above: in fine powders "
                "and at low pressure the gas conducts less."
            ),
            ("For U the temperature across the tube is a parabola, as with an even heat source or far from the inlet."),
        ),
        limitations=(
            "Measured values scatter by 20 % and more with the packing and the state of the surface.",
            (
                "In particles above a few centimetres the temperature differs across each particle and the radiation "
                "term is too high."
            ),
            "The conductivity along the flow is larger; it is not given here.",
        ),
        sources=(
            STILL,
            FLOWING,
            PARABOLA,
        ),
        related=(
            "mechanical/H-1008",
            "mechanical/H-3304",
            "mechanical/S-6301",
        ),
        formula=_formula,
    )
)
