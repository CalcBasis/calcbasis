"""mechanical/C-8405 — Foundation block of a pump, a fan or another small rotating machine (GB 50040 and IS 2974-4)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._gb import gb50040, is2974_4, positive, zero
from ._machine import SCOPE, amplification, angular, damping

CALC_ID = "mechanical/C-8405"


def _formula(v, ctx):
    a, b, h = v["base_x"], v["base_y"], v["height"]
    area = a * b
    block = v["concrete_density"] * area * h
    mass = block + v["machine_mass"]
    pressure = 9.80665 * mass / area
    ratio = block / v["machine_mass"]
    shift = 100.0 * max(v["machine_x"] / a, v["machine_y"] / b) * v["machine_mass"] / mass
    uses = {
        "mass_use": 100.0 * 2.5 / ratio,
        "pressure_use": 100.0 * pressure / (0.8 * v["bearing_capacity"]),
        "eccentricity_use": 100.0 * shift / 5.0,
    }
    result = {"mass_ratio": ratio, "pressure": pressure, "eccentricity": shift, "foundation_mass": block}
    dynamic = ("coefficient", "speed", "exciting_force", "damping")
    given = [n for n in dynamic if v[n] is not None]
    if given and len(given) < len(dynamic):
        raise CalcError(
            "missing_input", f"{CALC_ID}: the vibration needs {', '.join(dynamic)}.", hint="Give all four or none."
        )
    if given:
        stiffness = v["coefficient"] * area
        natural = math.sqrt(stiffness / mass)
        omega = angular(v["speed"])
        size = v["exciting_force"] / stiffness * amplification(omega, natural, v["damping"], CALC_ID) * 1e6
        uses["vibration_use"] = 100.0 * size / v["vibration_limit"]
        if 0.8 <= omega / natural <= 1.25:
            ctx.warn("near_resonance", "The natural frequency lies within 20 % of the speed: change the block.")
        result.update(natural_frequency=natural / (2.0 * math.pi), frequency_ratio=omega / natural, displacement=size)
    top = max(uses.values())
    if top > 100.0 * (1.0 + 1e-9):
        names = {
            "mass_use": "mass ratio",
            "pressure_use": "soil pressure",
            "eccentricity_use": "eccentricity",
            "vibration_use": "vibration",
        }
        ctx.warn("not_enough", f"Not met: {', '.join(names[n] for n, u in uses.items() if u > 100.0 * (1.0 + 1e-9))}.")
    return {"utilization": top, **result, **uses}


register(
    Calculation(
        id=CALC_ID,
        name="Foundation block of a pump, a fan or another small rotating machine (GB 50040 and IS 2974-4)",
        version="1.0.0",
        summary="Checks of a simple block for a pump or a fan: mass ratio, eccentricity, soil pressure, and, with the stiffness of the soil, natural frequency and vertical vibration, to GB 50040-2020 and IS 2974-4.",
        keywords=(
            "水泵的混凝土基础",
            "水泵基础够不够重",
            "pump foundation",
            "fan foundation",
            "small machine foundation",
            "block foundation",
            "mass ratio",
            "rotating machine",
            "水泵基础",
            "风机基础",
            "小型设备基础",
            "设备基础",
            "质量比",
            "块式基础",
            "动力机器基础",
            "GB 50040",
            "IS 2974",
        ),
        inputs=(
            positive("machine_mass", "Mass of the machine with motor and frame.", "t", "m_m"),
            positive("base_x", "Side of the base along x.", "m", "a"),
            positive("base_y", "Side of the base along y.", "m", "b"),
            positive("height", "Height of the block.", "m", "h"),
            positive(
                "concrete_density",
                "Density of the reinforced concrete.",
                "t/m**3",
                "ρ_c",
                default=2.5,
                default_reason="usual value for reinforced concrete",
            ),
            positive(
                "bearing_capacity",
                "Characteristic bearing capacity, corrected for depth and width (C-2001).",
                "kPa",
                "f_a",
            ),
            zero(
                "machine_x",
                "Distance of the centre of gravity of the machine from the centre of the block, along x.",
                "m",
                "x_m",
                "the machine stands in the middle",
            ),
            zero("machine_y", "The same distance along y.", "m", "y_m", "the machine stands in the middle"),
            positive(
                "coefficient",
                "Coefficient of vertical stiffness of the ground for this base (C-8001), for the vibration.",
                "kN/m**3",
                "C_z",
                False,
            ),
            positive("speed", "Speed of the machine.", "rpm", "n", False),
            positive("exciting_force", "Vertical exciting force of the machine (L-9011).", "kN", "F_v", False),
            damping("damping", "Damping ratio of the vertical vibration (C-8003).", "ζ_z", False),
            positive(
                "vibration_limit",
                "Allowed amplitude of the vibration.",
                "um",
                "u_a",
                default=200.0,
                default_reason="guide value of IS 2974-4, 5.4, for machines of low frequency",
            ),
        ),
        outputs=(
            Output("utilization", "Largest value over its limit.", "percent", "η"),
            Output("mass_ratio", "Mass of the block over that of the machine.", "1", "r_m"),
            Output("pressure", "Mean static pressure below the block.", "kPa", "p"),
            Output("eccentricity", "Eccentricity over the side of the base.", "percent", "ε"),
            Output("natural_frequency", "Natural frequency of the vertical vibration.", "Hz", "f_n"),
            Output("frequency_ratio", "Speed over the natural frequency.", "1", "r"),
            Output("displacement", "Amplitude of the vertical vibration.", "um", "u"),
            Output("foundation_mass", "Mass of the block.", "t", "m_f"),
            Output("mass_use", "Mass ratio against 2.5.", "percent", "η_m"),
            Output("pressure_use", "Pressure against 0.8 of the bearing capacity.", "percent", "η_p"),
            Output("eccentricity_use", "Eccentricity against 5 %.", "percent", "η_ε"),
            Output("vibration_use", "Vibration against its limit.", "percent", "η_u"),
        ),
        formulas=(
            "m_f = ρ_c·a·b·h, r_m = m_f/m_m, η_m = 2.5/r_m",
            "p = g·(m_f + m_m)/(a·b), η_p = p/(0.8·f_a)",
            "ε = max(x_m/a, y_m/b)·m_m/(m_f + m_m), η_ε = ε/5 %",
            "f_n = √(C_z·a·b/(m_f + m_m))/(2·π), r = n/(60·f_n)",
            "u = F_v/(C_z·a·b)/√((1 − r²)² + 4·ζ_z²·r²), η_u = u/u_a",
            "η = max(η_m, η_p, η_ε, η_u)",
        ),
        assumptions=(
            "The block is one box on natural ground. No soil lies on it.",
            "The reduction of 0.7 for calculated ground (GB 50040, 3.4.11) is left out, on the safe side.",
        ),
        limitations=(
            SCOPE,
            "Horizontal forces and rocking are not included. For machines with large forces use C-8103.",
            "Fast machines need smaller amplitudes than 200 µm. Take the limit from the maker or from GB 50868.",
            "Water pressure and soil on the base are not included.",
        ),
        sources=(
            gb50040(
                "3.2.3, 3.3.1, 3.3.3, 5.2.1",
                "Eccentricity, soil pressure for rotating machines, and vertical vibration.",
            ),
            is2974_4("5.2.3, 5.3, 5.4, 5.5.2", "Mass ratio, distance from resonance, amplitude and soil pressure."),
        ),
        related=(
            "mechanical/C-8006",
            "mechanical/C-8101",
            "mechanical/C-8108",
            "mechanical/L-9011",
        ),
        formula=_formula,
    )
)
