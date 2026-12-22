"""mechanical/F-2107 — displacement of a progressing cavity pump."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import efficiency, speed
from ._oil import positive

PETROWIKI_PCP = Source(
    title="Downhole PC pumps",
    publisher="PetroWiki, Society of Petroleum Engineers",
    license_status="method_cited",
    url="https://petrowiki.spe.org/Downhole_PC_pumps",
    note="Read for the geometry: the displacement is a function of eccentricity, rotor diameter and stator pitch, the stator "
    "pitch is twice the rotor pitch, and one cavity with a tight elastomer stator holds about 410 to 620 kPa. The formulas "
    "of the page are pictures and were not read.",
)
CAVITY_GEOMETRY = Source(
    title="CalcBasis derivation: open cross-section between rotor and stator times the stator pitch",
    license_status="own_derivation",
    note="The slot of the stator is a rectangle of 4·e by d with two half circles; the round rotor takes its circle out of "
    "it, so 4·e·d stays open at every angle and at every place along the pump.",
)

CALC_ID = "mechanical/F-2107"


def _formula(v, ctx):
    e, d, pitch = v["eccentricity"], v["rotor_diameter"], v["stator_pitch"]
    volume = 4.0 * e * d * pitch / 1000.0
    ideal = volume * v["speed"] / 1000.0
    out = {
        "displacement": volume,
        "open_area": 4.0 * e * d / 100.0,
        "ideal_flow": ideal,
        "flow": ideal * v["volumetric_efficiency"],
        "axial_velocity": pitch * v["speed"] / 6.0e4,
        "stator_width": 4.0 * e + d,
    }
    if v["pressure_difference"] is not None:
        out["torque"] = v["pressure_difference"] * volume / (20.0 * math.pi) / v["mechanical_efficiency"]
        out["pitches_needed"] = v["pressure_difference"] / v["pressure_per_pitch"]
        out["stator_length_needed"] = out["pitches_needed"] * pitch
        if v["stator_length"] is not None and v["stator_length"] < out["stator_length_needed"] * (1.0 - 1e-9):
            ctx.warn("too_few_stages", "The stator is too short for this pressure: oil slips back and the flow falls.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Progressing cavity (eccentric screw) pump: displacement and flow",
        version="1.0.0",
        summary=(
            "Displacement of a progressing cavity pump with a single-start rotor from its eccentricity, rotor "
            "diameter and stator pitch, with the flow, the speed of the liquid along the pump, the torque and the "
            "length of stator a pressure needs."
        ),
        keywords=(
            "progressing cavity pump displacement",
            "eccentric screw pump",
            "Moineau pump",
            "mono pump flow",
            "single screw pump displacement",
            "单螺杆泵 排量",
            "螺杆泵 流量",
            "偏心螺杆泵",
            "莫诺泵",
            "螺杆泵 导程 级数",
        ),
        inputs=(
            positive(
                "eccentricity",
                "Eccentricity: distance of the middle of the rotor's round section from its axis.",
                "mm",
                "e",
            ),
            positive("rotor_diameter", "Diameter of the round section of the rotor.", "mm", "d"),
            positive("stator_pitch", "Pitch of the stator, twice the pitch of the rotor.", "mm", "P_s"),
            speed("pump"),
            efficiency(
                "volumetric_efficiency",
                "Volumetric efficiency.",
                "η_v",
                required=False,
                default=1.0,
                default_reason="ideal flow without slip",
            ),
            Param(
                "pressure_difference",
                "Pressure difference over the pump.",
                unit="bar",
                symbol="Δp",
                required=False,
                hard_min=0.0,
            ),
            efficiency(
                "mechanical_efficiency",
                "Mechanical efficiency, for the torque.",
                "η_m",
                required=False,
                default=1.0,
                default_reason="torque without friction",
            ),
            positive(
                "pressure_per_pitch",
                "Pressure difference one stator pitch holds.",
                "bar",
                "p_1",
                required=False,
                default=5.0,
                default_reason="middle of the 4.1 to 6.2 bar PetroWiki gives per cavity",
            ),
            positive("stator_length", "Length of the stator.", "mm", "L", required=False),
        ),
        outputs=(
            Output("displacement", "Volume per revolution.", "cm**3", "V"),
            Output("open_area", "Open cross-section between rotor and stator.", "cm**2", "A"),
            Output("ideal_flow", "Flow without slip.", "L/min", "Q_i"),
            Output("flow", "Flow with the volumetric efficiency.", "L/min", "Q"),
            Output("axial_velocity", "Speed of the liquid along the pump.", "m/s", "v"),
            Output("stator_width", "Longer width of the stator slot.", "mm", "b"),
            Output("torque", "Torque at the rotor.", "N*m", "T"),
            Output("pitches_needed", "Stator pitches the pressure needs.", "1", "z"),
            Output("stator_length_needed", "Stator length the pressure needs.", "mm", "L_n"),
        ),
        formulas=(
            "A = 4·e·d",
            "V = A·P_s",
            "Q_i = V·n, Q = η_v·Q_i",
            "v = P_s·n",
            "b = 4·e + d",
            "T = Δp·V/(2π·η_m)",
            "z = Δp/p_1, L_n = z·P_s",
        ),
        assumptions=(
            ("Rotor with one start in a stator with two. The interference between rotor and stator is left out."),
        ),
        limitations=(
            ("The starting torque of a dry or swollen elastomer stator is much higher than the running torque."),
            ("Worn pumps slip more: the flow falls with the pressure and rises with thick liquids."),
        ),
        sources=(
            CAVITY_GEOMETRY,
            PETROWIKI_PCP,
        ),
        related=(
            "mechanical/F-2101",
            "mechanical/F-2106",
            "mechanical/F-2001",
        ),
        formula=_formula,
    )
)
