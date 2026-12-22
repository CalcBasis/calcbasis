"""mechanical/L-9011 — dynamic forces of rotating and reciprocating machines."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-9011"


def _formula(v, ctx):
    omega = 2.0 * math.pi * v["speed"] / 60.0
    out = {"angular_speed": omega, "forcing_frequency": v["speed"] / 60.0}
    if v["machine"] == "rotating":
        if v["rotor_mass"] is None or (v["eccentricity"] is None) == (v["balance_grade"] is None):
            raise CalcError(
                "missing_input" if v["rotor_mass"] is None or v["eccentricity"] is None else "conflicting_inputs",
                f"{CALC_ID}: a rotating machine needs rotor_mass and either eccentricity or balance_grade.",
                hint="Balance grade G is the product of eccentricity and angular speed in mm/s.",
            )
        e = v["eccentricity"] if v["eccentricity"] is not None else v["balance_grade"] / omega
        out["dynamic_force"] = v["service_factor"] * v["rotor_mass"] * e / 1000.0 * omega**2 / 1000.0
        out["eccentricity_used"] = e
        return out
    names = ("reciprocating_mass", "crank_radius", "rod_length")
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a reciprocating machine needs {', '.join(missing)}.",
            hint="Piston, rod and crosshead mass, half the stroke, and the connecting rod length.",
        )
    ratio = v["crank_radius"] / v["rod_length"]
    if ratio > 0.5:
        raise CalcError(
            "out_of_scope", f"{CALC_ID}: crank radius over rod length is above 0.5.", hint="Check the lengths."
        )
    unit = v["crank_radius"] / 1000.0 * omega**2 / 1000.0
    primary = v["reciprocating_mass"] * unit
    out |= {
        "primary_force": primary,
        "secondary_force": primary * ratio,
        "rotating_force": v["rotating_mass"] * unit,
        "dynamic_force": v["service_factor"] * (primary * (1.0 + ratio) + v["rotating_mass"] * unit),
    }
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Dynamic force of rotating and reciprocating machines",
        version="1.0.0",
        summary="Unbalance force of a rotor from its eccentricity or balance grade, and the primary, secondary and rotating inertia forces of a single-cylinder reciprocating machine.",
        keywords=(
            "machine foundation",
            "unbalance force",
            "balance grade",
            "reciprocating compressor",
            "primary force",
            "secondary force",
            "dynamic load",
            "机器扰力",
            "不平衡力",
            "往复式压缩机",
            "活塞惯性力",
            "动力基础",
            "动平衡等级",
        ),
        inputs=(
            Param(
                "machine",
                "rotating: fan, motor, pump, turbine; reciprocating: one cylinder of a piston machine.",
                kind="choice",
                choices=("rotating", "reciprocating"),
            ),
            Param("speed", "Speed.", unit="rpm", symbol="n", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "rotor_mass",
                "Mass of the rotor.",
                unit="kg",
                symbol="m_r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "eccentricity",
                "Eccentricity of the mass centre of the rotor in operation.",
                unit="mm",
                symbol="e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "balance_grade",
                "Balance grade, eccentricity times angular speed.",
                unit="mm/s",
                symbol="G",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "reciprocating_mass",
                "Mass of piston, piston rod and crosshead, with the reciprocating part of the connecting rod.",
                unit="kg",
                symbol="m_rec",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rotating_mass",
                "Unbalanced rotating mass of the crank, reduced to the crank radius, after counterweights.",
                unit="kg",
                symbol="m_rot",
                hard_min=0.0,
                default=0.0,
                default_reason="Balanced crank.",
            ),
            Param(
                "crank_radius",
                "Crank radius, half the stroke.",
                unit="mm",
                symbol="r",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rod_length",
                "Length of the connecting rod.",
                unit="mm",
                symbol="l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "service_factor",
                "Factor for the loss of balance in service, as set by the design code or the owner.",
                symbol="S_f",
                hard_min=1.0,
                hard_max=10.0,
                default=1.0,
                default_reason="No increase.",
            ),
        ),
        outputs=(
            Output(
                "dynamic_force",
                "Largest dynamic force with the service factor. Reciprocating: along the cylinder at top dead centre.",
                "kN",
                "F_dyn",
            ),
            Output("primary_force", "Amplitude of the primary force, at the speed of the machine.", "kN", "F_1"),
            Output("secondary_force", "Amplitude of the secondary force, at twice the speed.", "kN", "F_2"),
            Output("rotating_force", "Rotating unbalance force of the crank.", "kN", "F_rot"),
            Output("eccentricity_used", "Eccentricity used.", "mm", "e_used"),
            Output("forcing_frequency", "Frequency of the primary force.", "Hz", "f"),
            Output("angular_speed", "Angular speed.", "rad/s", "ω"),
        ),
        formulas=(
            "ω = 2 π n/60, f = n/60",
            "rotating: F_dyn = S_f m_r e ω², e = G/ω",
            "reciprocating: F_1 = m_rec r ω², F_2 = F_1 r/l, F_rot = m_rot r ω²",
            "reciprocating: F_dyn = S_f [F_1 (1 + r/l) + F_rot]",
        ),
        assumptions=(
            "Rigid rotor; constant speed.",
            "The piston acceleration is developed to the second order: r ω² (cos ω t + (r/l) cos 2 ω t). At top dead centre the exact value is the same.",
        ),
        limitations=(
            "One cylinder. For several cylinders add the forces with their crank angles; couples are not included.",
            "Gas forces are internal and balance in the frame.",
            "Codes and manufacturers often give larger design forces; use the data of the manufacturer when available.",
        ),
        sources=(
            Source(
                title="Inertia forces of rotors and crank drives",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Second law of motion",
                note="Own derivation: centripetal force of an eccentric mass and the slider-crank acceleration; a unit test compares it with the exact motion of the piston.",
            ),
        ),
        related=(
            "mechanical/L-9005",
            "mechanical/L-9001",
        ),
        formula=_formula,
    )
)
