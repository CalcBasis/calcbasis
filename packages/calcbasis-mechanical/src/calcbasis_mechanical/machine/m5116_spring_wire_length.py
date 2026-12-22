"""mechanical/M-5116 — wire length and mass of a helical spring."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._spring import active, coil, index, wire

CALC_ID = "mechanical/M-5116"

HELIX = Source(
    title="Length of a helix",
    license_status="own_derivation",
    note="Unrolled, one coil is the long side of a triangle with the sides π·D and the pitch.",
)


def _formula(v, ctx):
    d, big_d, n = v["wire_diameter"], v["coil_diameter"], v["active_coils"]
    index(CALC_ID, ctx, d, big_d)
    pitch = d if v["pitch"] is None else v["pitch"]
    if pitch < d * (1.0 - 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a pitch of {pitch:g} mm is less than the wire diameter of {d:g} mm.",
            hint="Coils that touch have a pitch equal to the wire diameter; leave pitch out for them.",
        )
    turn = math.hypot(math.pi * big_d, pitch)
    end_turn = math.hypot(math.pi * big_d, d)
    wire_length = n * turn + v["closed_coils"] * end_turn + v["extra_length"]
    mass = v["density"] * math.pi * d**2 / 4.0 * wire_length * 1e-9
    result = {
        "wire_length": wire_length / 1000.0,
        "spring_mass": mass,
        "pitch_angle": math.degrees(math.atan2(pitch, math.pi * big_d)),
        "turn_length": turn,
    }
    if v["quantity"] is not None:
        result["total_length"] = wire_length * v["quantity"] / 1000.0
        result["total_mass"] = mass * v["quantity"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Spring wire length and mass",
        version="1.0.0",
        summary="Length of the wire, mass and pitch angle of a coil spring, for one spring and for a whole lot.",
        keywords=(
            "spring wire length",
            "developed length of a spring",
            "spring weight",
            "mass of a spring",
            "弹簧展开长度",
            "弹簧重量",
            "弹簧用料",
            "钢丝长度",
        ),
        inputs=(
            wire(),
            coil(),
            active("Coils with the pitch given below."),
            positive(
                "pitch",
                "Pitch of the active coils without load. Leave out for coils that touch, as in tension springs.",
                "mm",
                "p",
                required=False,
            ),
            Param(
                "closed_coils",
                "Coils that lie against each other, such as the two end coils of a compression spring.",
                symbol="n_e",
                default=0.0,
                default_reason="no closed end coils",
                hard_min=0.0,
            ),
            Param(
                "extra_length",
                "Straight or bent wire besides the coils, such as hooks and arms.",
                unit="mm",
                symbol="l_x",
                default=0.0,
                default_reason="no hooks or arms",
                hard_min=0.0,
            ),
            positive(
                "density",
                "Density of the wire.",
                "kg/m**3",
                "ρ",
                required=False,
                default=7850.0,
                default_reason="spring steel",
            ),
            Param(
                "quantity",
                "Number of springs in the lot.",
                symbol="N",
                required=False,
                hard_min=1.0,
                whole=True,
            ),
        ),
        outputs=(
            Output("wire_length", "Length of the wire of one spring.", "m", "l"),
            Output("spring_mass", "Mass of one spring.", "kg", "m"),
            Output("pitch_angle", "Angle of the active coils to the plane across the axis.", "deg", "α"),
            Output("turn_length", "Wire length of one active coil.", "mm", "l_1"),
            Output("total_length", "Wire length of the lot.", "m", "l_N"),
            Output("total_mass", "Mass of the lot.", "kg", "m_N"),
        ),
        formulas=(
            "l_1 = √((π·D)² + p²), tan α = p/(π·D)",
            "l = n·l_1 + n_e·√((π·D)² + d²) + l_x",
            "m = ρ·π·d²/4·l",
            "l_N = N·l, m_N = N·m",
        ),
        assumptions=("The mean coil diameter is the same over the whole spring.",),
        limitations=(
            "Ground ends lose a little material; the mass is that before grinding.",
            "Waste at the start and the end of a wire coil is not included.",
        ),
        sources=(HELIX,),
        related=("mechanical/M-5101", "mechanical/M-5103", "mechanical/M-5203"),
        formula=_formula,
    )
)
