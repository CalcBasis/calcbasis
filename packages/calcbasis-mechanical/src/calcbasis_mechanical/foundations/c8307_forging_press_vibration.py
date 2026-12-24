"""mechanical/C-8307 — Foundation of a forging or stamping press: vibration (GB 50040)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50040, positive, zero
from ._machine import damping
from .c8304_shock_factor import shock

CALC_ID = "mechanical/C-8307"
SCOPE = "Follows GB 50040-2020, 7.2. The forces come from the maker or from GB/T 51228."
NEEDS = {
    "start": ("vertical_force", "vertical_stiffness", "mass", "pulse_time", "vertical_damping"),
    "forging": ("nominal_force", "vertical_stiffness", "mass", "column_stiffness", "upper_mass"),
    "screw": ("twist_moment", "twist_stiffness", "twist_inertia", "pulse_time", "twist_damping"),
}
SWAY = (
    "sway_stiffness",
    "rocking_stiffness",
    "rocking_inertia",
    "height_above",
    "height_below",
    "edge_distance",
    "first_damping",
    "second_damping",
)


def _formula(v, ctx):
    stage = v["stage"]

    def ask(names, why):
        lost = [k for k in names if v[k] is None]
        if lost:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: {why} also needs {', '.join(lost)}.",
                hint="Give them, or choose another stage.",
            )

    ask(NEEDS[stage], f"stage {stage}")

    def factor(omega, zeta):
        if zeta >= 1.0 - 1e-9:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: such a damped foundation does not vibrate.",
                hint="Damping ratios must be below 1.",
            )
        ratio = v["pulse_time"] * omega / (2.0 * math.pi)
        if not 1e-4 <= ratio <= 20.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the pulse is {ratio:.3g} natural periods long.",
                hint="pulse_time is in s. The calculation covers 0.0001 to 20 periods.",
            )
        return shock(v["pulse_shape"], ratio, zeta)[0]

    if stage == "screw":
        omega = math.sqrt(v["twist_stiffness"] / v["twist_inertia"])
        eta = factor(omega, v["twist_damping"])
        turn = 0.6 * v["twist_moment"] / v["twist_stiffness"] * eta
        result = {"twist_angle": 1000.0 * turn, "twist_frequency": omega / (2.0 * math.pi), "twist_shock_factor": eta}
        if v["edge_distance"] is not None:
            result["corner_displacement"] = 1e6 * turn * v["edge_distance"]
        return result
    k, m = v["vertical_stiffness"], v["mass"]
    square = k / m
    result = {"vertical_frequency": math.sqrt(square) / (2.0 * math.pi)}
    if stage == "forging":
        upper = v["column_stiffness"] / v["upper_mass"]
        if upper <= square * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the frame of the press is softer than the foundation on the soil.",
                hint="The formula holds only when the frequency of the frame lies above that of the foundation.",
            )
        move = 1.2 * v["nominal_force"] / k * square / (upper - square)
        return result | {
            "vertical_displacement": 1e6 * move,
            "frame_frequency": math.sqrt(upper) / (2.0 * math.pi),
            "largest_displacement": 1e6 * move,
        }
    force = v["vertical_force"]
    eta = factor(math.sqrt(square), v["vertical_damping"])
    up = 0.6 * force / k * eta
    result |= {"vertical_displacement": 1e6 * up, "vertical_shock_factor": eta, "largest_displacement": 1e6 * up}
    push, twist, off = v["horizontal_force"], v["rocking_moment"], v["load_offset"]
    if push == 0.0 and twist == 0.0 and off == 0.0:
        return result
    ask(SWAY, "a horizontal force, a moment or an offset")
    j, h1, h2 = v["rocking_inertia"], v["height_above"], v["height_below"]
    wx = v["sway_stiffness"] / m
    wr = (v["rocking_stiffness"] + v["sway_stiffness"] * h2**2) / j
    if v["rocking_stiffness"] <= 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: rocking_stiffness must be above zero.", hint="In kN·m per rad.")
    root = math.sqrt((wx - wr) ** 2 + 4.0 * m * h2**2 / j * wx**2)
    w1, w2 = (wx + wr - root) / 2.0, (wx + wr + root) / 2.0
    r1, r2 = wx * h2 / (wx - w1), wx * h2 / (w2 - wx)
    arm = h1 + v["force_height"]
    m1, m2 = twist + push * (arm + r1) + force * off, twist + push * (arm - r2) + force * off
    e1, e2 = factor(math.sqrt(w1), v["first_damping"]), factor(math.sqrt(w2), v["second_damping"])
    a1, a2 = 0.9 * m1 / ((j + m * r1**2) * w1) * e1, 0.9 * m2 / ((j + m * r2**2) * w2) * e2
    edge = up + (abs(a1) + abs(a2)) * v["edge_distance"]
    side = abs(a1) * (h1 + r1) + abs(a2 * (h1 - r2))
    return result | {
        "edge_displacement": 1e6 * edge,
        "horizontal_displacement": 1e6 * side,
        "largest_displacement": 1e6 * max(edge, side),
        "first_frequency": math.sqrt(w1) / (2.0 * math.pi),
        "second_frequency": math.sqrt(w2) / (2.0 * math.pi),
        "first_center": r1,
        "second_center": r2,
        "first_moment": m1,
        "second_moment": m2,
        "first_shock_factor": e1,
        "second_shock_factor": e2,
        "first_angle": 1000.0 * a1,
        "second_angle": 1000.0 * a2,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Foundation of a forging or stamping press: vibration (GB 50040)",
        version="1.0.0",
        summary="Movement of the foundation of a mechanical press at the start, of a hot forging press at the forging stroke, or of a screw press that turns its foundation, to GB 50040-2020, 7.2.",
        keywords=(
            "压力机启动 基础振动",
            "press foundation move when the press starts",
            "forging press",
            "stamping press",
            "screw press",
            "hot die forging press",
            "machine foundation",
            "vibration",
            "starting load",
            "coupled sliding and rocking",
            "pulse load",
            "热模锻压力机",
            "螺旋压力机",
            "通用机械压力机",
            "压力机基础",
            "启动阶段",
            "锻压阶段",
            "振动位移",
            "动力机器基础",
            "GB 50040",
        ),
        inputs=(
            Param(
                "stage",
                "start: the clutch starts a mechanical or hot forging press. forging: stroke of a hot forging press. screw: stroke of a screw press.",
                kind="choice",
                choices=("start", "forging", "screw"),
            ),
            positive(
                "vertical_force",
                "start: peak of the vertical force through the centre of the foundation.",
                "kN",
                "F_vz",
                False,
            ),
            positive(
                "vertical_stiffness",
                "start, forging: vertical stiffness of the ground or the piles (C-8002).",
                "kN/m",
                "K_z",
                False,
            ),
            positive("mass", "start, forging: mass of foundation, press and soil on the steps.", "t", "m", False),
            Param(
                "pulse_shape",
                "start, screw: shape of the pulse over time (see C-8304).",
                kind="choice",
                choices=("sawtooth", "triangle", "half_sine", "versine", "rectangle"),
                default="rectangle",
                default_reason="moves the foundation most",
            ),
            positive("pulse_time", "start, screw: length of the pulse.", "s", "t_0", False),
            damping("vertical_damping", "start: damping ratio of the vertical movement.", "ζ_z", False),
            zero("horizontal_force", "start: peak of the horizontal force.", "kN", "F_vx", "no horizontal force"),
            zero(
                "force_height",
                "start: height of the horizontal force above the top of the foundation.",
                "m",
                "h_0",
                "force at the top of the foundation",
            ),
            zero("rocking_moment", "start: peak of the rocking moment.", "kN*m", "M_φ", "no moment"),
            zero(
                "load_offset",
                "start: distance of the vertical force from the centre.",
                "m",
                "e_x",
                "force through the centre",
            ),
            positive("sway_stiffness", "start: horizontal stiffness.", "kN/m", "K_x", False),
            positive("rocking_stiffness", "start: rocking stiffness.", "kN*m", "K_φ", False),
            positive(
                "rocking_inertia",
                "start: mass moment of inertia about the axis through the centre of gravity.",
                "t*m**2",
                "J_φ",
                False,
            ),
            positive(
                "height_above",
                "start: height of the top of the foundation above the centre of gravity.",
                "m",
                "h_1",
                False,
            ),
            positive("height_below", "start: height of the centre of gravity above the base.", "m", "h_2", False),
            positive("edge_distance", "start, screw: distance of the control point from the axis.", "m", "l_x", False),
            damping("first_damping", "start: damping ratio of the first coupled shape.", "ζ_1", False),
            damping("second_damping", "start: damping ratio of the second coupled shape.", "ζ_2", False),
            positive("nominal_force", "forging: nominal force of the press.", "kN", "F_H", False),
            positive(
                "column_stiffness", "forging: stiffness of all columns of the press together.", "kN/m", "K_1", False
            ),
            positive(
                "upper_mass",
                "forging: mass of the parts above the columns, the heaviest upper die and half of the columns.",
                "t",
                "m_1",
                False,
            ),
            positive("twist_moment", "screw: peak of the twisting moment.", "kN*m", "M_ψ", False),
            positive("twist_stiffness", "screw: twisting stiffness of the foundation.", "kN*m", "K_ψ", False),
            positive("twist_inertia", "screw: mass moment of inertia about the vertical axis.", "t*m**2", "J_ψ", False),
            damping("twist_damping", "screw: damping ratio of the twisting movement.", "ζ_ψ", False),
        ),
        outputs=(
            Output("largest_displacement", "start, forging: largest displacement.", "um", "u_max"),
            Output("vertical_displacement", "Vertical displacement of the centre.", "um", "u_z"),
            Output("edge_displacement", "start: vertical displacement of the control point.", "um", "u_ze"),
            Output("horizontal_displacement", "start: horizontal displacement of the top.", "um", "u_xe"),
            Output("vertical_frequency", "Vertical natural frequency.", "Hz", "f_nz"),
            Output("frame_frequency", "forging: natural frequency of the press frame.", "Hz", "f_nm"),
            Output("vertical_shock_factor", "start: shock factor of the vertical movement.", "1", "η_z"),
            Output("first_frequency", "start: first coupled frequency.", "Hz", "f_1"),
            Output("second_frequency", "start: second coupled frequency.", "Hz", "f_2"),
            Output(
                "first_center", "start: centre of turning of the first shape, below the centre of gravity.", "m", "ρ_1"
            ),
            Output(
                "second_center",
                "start: centre of turning of the second shape, above the centre of gravity.",
                "m",
                "ρ_2",
            ),
            Output("first_moment", "start: moment about the first centre.", "kN*m", "M_1"),
            Output("second_moment", "start: moment about the second centre.", "kN*m", "M_2"),
            Output("first_shock_factor", "start: shock factor of the first shape.", "1", "η_1"),
            Output("second_shock_factor", "start: shock factor of the second shape.", "1", "η_2"),
            Output("first_angle", "start: turning in the first shape.", "mrad", "u_1"),
            Output("second_angle", "start: turning in the second shape.", "mrad", "u_2"),
            Output("twist_angle", "screw: twisting angle.", "mrad", "u_ψ"),
            Output("twist_frequency", "screw: natural frequency of twisting.", "Hz", "f_ψ"),
            Output("twist_shock_factor", "screw: shock factor.", "1", "η_ψ"),
            Output("corner_displacement", "screw: horizontal displacement of the control point.", "um", "u_c"),
        ),
        formulas=(
            "start: u_z = 0.6·F_vz·η_z/K_z, ω_z² = K_z/m, f = ω/(2·π)",
            "ω_x² = K_x/m, ω_φ² = (K_φ + K_x·h_2²)/J_φ",
            "ω_1,2² = 0.5·(ω_x² + ω_φ² ∓ √((ω_x² − ω_φ²)² + 4·m·h_2²·ω_x⁴/J_φ))",
            "ρ_1 = ω_x²·h_2/(ω_x² − ω_1²), ρ_2 = ω_x²·h_2/(ω_2² − ω_x²)",
            "M_1 = M_φ + F_vx·(h_1 + h_0 + ρ_1) + F_vz·e_x, M_2 = M_φ + F_vx·(h_1 + h_0 − ρ_2) + F_vz·e_x",
            "u_1 = 0.9·M_1·η_1/((J_φ + m·ρ_1²)·ω_1²), u_2 = 0.9·M_2·η_2/((J_φ + m·ρ_2²)·ω_2²)",
            "u_ze = u_z + (|u_1| + |u_2|)·l_x, u_xe = |u_1|·(h_1 + ρ_1) + |u_2·(h_1 − ρ_2)|",
            "forging: u_z = 1.2·(F_H/K_z)·ω_z²/(ω_m² − ω_z²), ω_m² = K_1/m_1",
            "screw: u_ψ = 0.6·M_ψ·η_ψ/K_ψ, ω_ψ² = K_ψ/J_ψ, u_c = u_ψ·l_x",
        ),
        assumptions=(
            "The foundation is a rigid block on springs with damping.",
            "All pulses at the start begin together and have the same shape and length.",
        ),
        limitations=(
            SCOPE,
            "The factors 0.6, 0.9 and 1.2 are those of the standard; they fit the formulas to measurements.",
            "The standard adds the two shapes with their signs. This calculation adds their sizes, because the peaks can come at any time; the result is the same or larger.",
            "The standard gives limits for the movement in GB 50868; they are not checked here.",
            "Shock factors are solved exactly here. The standard has tables in Annex D, see C-8304.",
        ),
        sources=(
            gb50040("7.2.1 to 7.2.5 and Annex D", "Movement at the start, at the forging stroke and of screw presses."),
        ),
        related=(
            "mechanical/C-8304",
            "mechanical/C-8002",
            "mechanical/C-8103",
        ),
        formula=_formula,
    )
)
