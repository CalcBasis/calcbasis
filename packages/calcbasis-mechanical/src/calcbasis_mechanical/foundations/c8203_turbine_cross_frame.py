"""mechanical/C-8203 — Vertical vibration of a turbine foundation cross frame (GB 50040)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50040, positive, zero
from ._machine import SCOPE

CALC_ID = "mechanical/C-8203"
_ROTOR = {3000.0: 2.0e-5, 1500.0: 6.4e-5}
_SPACE = {"edge": (1.30, 1.30), "middle": (1.00, 0.70)}
_PEAK = 8.0


def _formula(v, ctx):
    speed = v["speed"]
    offset = next((x for n, x in _ROTOR.items() if abs(speed - n) < 1.0), None)
    if offset is None:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the factors are for 1500 and 3000 r/min.",
            hint="For another speed use a frame model in space.",
        )
    e = v["elastic_modulus"] * 1000.0
    span, high = v["span"], v["column_height"]
    ratio = high * v["beam_inertia"] / (span * v["column_inertia"])
    bend = span**3 / (96.0 * e * v["beam_inertia"]) * (1.0 + 2.0 * ratio) / (2.0 + ratio)
    k1 = 1.0 / (bend + 0.6 * span / (e * v["beam_area"]))
    k2 = 2.0 * e * v["column_area"] / high
    m1 = v["beam_load_mass"] + 0.5 * v["beam_mass"]
    m2 = v["column_load_mass"] + 0.5 * (v["column_mass"] + v["beam_mass"])
    total = k1 / m1 + (k1 + k2) / m2
    root = math.sqrt(total**2 - 4.0 * k1 * k2 / (m1 * m2))
    first, second = math.sqrt((total - root) / 2.0), math.sqrt((total + root) / 2.0)
    omega = 2.0 * math.pi * speed / 60.0
    g1, g2 = v["rotor_mass_beam"], v["rotor_mass_columns"]
    result = {}
    largest = 0.0
    for i, (w, beta) in enumerate(zip((first, second), _SPACE[v["frame"]], strict=True)):
        if i == 1 and w > 0.131 * speed * (1.0 + 1e-9):
            break
        shape = (k1 - m1 * w * w) / k1
        size = offset * beta * _PEAK * math.sqrt(g1**2 + (g2 * shape) ** 2) / (m1 + m2 * shape**2)
        result |= {
            f"beam_displacement_{i + 1}": size * 1e6,
            f"column_displacement_{i + 1}": abs(size * shape) * 1e6,
            f"mode_shape_{i + 1}": shape,
        }
        largest = max(largest, size, abs(size * shape))
    if first < 0.75 * omega * (1.0 - 1e-9):
        ctx.warn(
            "soft_frame",
            "The first natural frequency is below 0.75 times the speed. The machine passes it only while it starts, so the displacement at full speed is smaller than this.",
        )
    limit = v["allowed_displacement"]
    if limit is not None:
        use = 100.0 * largest * 1e6 / limit
        result["utilization"] = use
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("vibration_too_large", f"The vibration is {use:.4g} % of the limit.")
    turn = 2.0 * math.pi
    return {
        "first_frequency": first / turn,
        "second_frequency": second / turn,
        "largest_displacement": largest * 1e6,
        "beam_stiffness": k1,
        "column_stiffness": k2,
        "beam_point_mass": m1,
        "column_point_mass": m2,
        "stiffness_ratio": ratio,
    } | result


register(
    Calculation(
        id=CALC_ID,
        name="Vertical vibration of a turbine foundation cross frame (GB 50040)",
        version="1.0.0",
        summary="Natural frequencies and vertical vibration of the cross frame of a turbine generator foundation as a system with two masses, to GB 50040-2020, Appendix B.2.",
        keywords=(
            "beam below a turbine shakes",
            "汽轮机基础横梁振动",
            "turbine foundation",
            "cross frame",
            "two degrees of freedom",
            "natural frequency",
            "vertical vibration",
            "frame foundation",
            "table-top foundation",
            "GB 50040",
            "汽轮发电机组基础",
            "横向框架",
            "双自由度",
            "竖向振动",
            "固有频率",
            "框架式基础",
            "振动位移",
        ),
        inputs=(
            Param("frame", "Place of the frame in the foundation.", kind="choice", choices=("edge", "middle")),
            positive("speed", "Speed of the machine, 1500 or 3000 r/min.", "rpm", "n"),
            positive("span", "Span of the cross beam to calculate with.", "m", "l_f"),
            positive("column_height", "Height of the columns to calculate with.", "m", "h_p"),
            positive("beam_inertia", "Second moment of area of the cross beam.", "m**4", "I_b"),
            positive("beam_area", "Section area of the cross beam.", "m**2", "A_b"),
            positive("column_inertia", "Second moment of area of one column.", "m**4", "I_c"),
            positive("column_area", "Section area of one column.", "m**2", "A_c"),
            positive("elastic_modulus", "Elastic modulus of the concrete.", "MPa", "E_c"),
            positive("beam_load_mass", "Mass of the machine on the middle of the beam.", "t", "m_m"),
            positive(
                "column_load_mass",
                "Mass on the tops of both columns, from the longitudinal beams and the machine.",
                "t",
                "m_N",
            ),
            positive("beam_mass", "Mass of the cross beam.", "t", "m_b"),
            positive("column_mass", "Mass of both columns.", "t", "m_c"),
            zero(
                "rotor_mass_beam",
                "Mass of the rotor that rests on the middle of the beam.",
                "t",
                "m_g1",
                "no bearing on the beam",
            ),
            zero(
                "rotor_mass_columns",
                "Mass of the rotor that rests on the tops of both columns.",
                "t",
                "m_g2",
                "no bearing on the columns",
            ),
            positive("allowed_displacement", "Allowed amplitude, for example from C-8008.", "um", "u_a", False),
        ),
        outputs=(
            Output("first_frequency", "First natural frequency.", "Hz", "f_n1"),
            Output("second_frequency", "Second natural frequency.", "Hz", "f_n2"),
            Output("largest_displacement", "Largest vertical amplitude.", "um", "u_max"),
            Output("beam_displacement_1", "Amplitude of the middle of the beam, first mode.", "um", "u_11"),
            Output("column_displacement_1", "Amplitude of the column tops, first mode.", "um", "u_21"),
            Output("mode_shape_1", "Movement of the column tops over that of the beam, first mode.", "1", "X_21"),
            Output("beam_displacement_2", "Amplitude of the middle of the beam, second mode.", "um", "u_12"),
            Output("column_displacement_2", "Amplitude of the column tops, second mode.", "um", "u_22"),
            Output("mode_shape_2", "Movement of the column tops over that of the beam, second mode.", "1", "X_22"),
            Output("beam_stiffness", "Stiffness of the beam in its middle.", "kN/m", "K_1"),
            Output("column_stiffness", "Stiffness of both columns.", "kN/m", "K_2"),
            Output("beam_point_mass", "Mass at the middle of the beam.", "t", "m_1"),
            Output("column_point_mass", "Mass at the tops of the columns.", "t", "m_2"),
            Output("stiffness_ratio", "Stiffness ratio of beam and column.", "1", "δ"),
            Output("utilization", "Largest amplitude over the allowed one.", "percent", "η"),
        ),
        formulas=(
            "δ = h_p·I_b/(l_f·I_c)",
            "K_1 = 1/(l_f³/(96·E_c·I_b)·(1 + 2·δ)/(2 + δ) + 3·l_f/(5·E_c·A_b)), K_2 = 2·E_c·A_c/h_p",
            "m_1 = m_m + 0.5·m_b, m_2 = m_N + 0.5·(m_c + m_b)",
            "ω_n1², ω_n2² = ½·((K_1/m_1 + (K_1 + K_2)/m_2) ∓ √((K_1/m_1 + (K_1 + K_2)/m_2)² − 4·K_1·K_2/(m_1·m_2))), f = ω_n/(2·π)",
            "X_2j = (K_1 − m_1·ω_nj²)/K_1",
            "u_1j = α_p·β_j·η_max·√(m_g1² + (m_g2·X_2j)²)/(m_1 + m_2·X_2j²), u_2j = u_1j·|X_2j|, η_max = 8",
            "α_p = 0.02 mm at 3000 r/min, 0.064 mm at 1500 r/min",
            "β_1 = β_2 = 1.30 edge frame, β_1 = 1.00, β_2 = 0.70 middle frame",
            "second mode only for ω_n2 ≤ 0.131·n",
        ),
        assumptions=(
            "The frame is replaced by the middle of the beam and the tops of the columns, each with one mass.",
            "The machine may run at the natural frequency; the dynamic factor is then 8, for a damping ratio of 0.0625.",
        ),
        limitations=(
            SCOPE,
            "The picture of the frequency formula in the standard shows a square root over the whole expression. That does not fit the units; the frequency squared is meant.",
            "The standard prefers a frame model in space. This is the short method of 4.1.5 for frames in planes.",
            "Horizontal vibration is not in this calculation.",
        ),
        sources=(gb50040("4.1.5 and Appendix B.2", "Cross frame with two masses."),),
        related=(
            "mechanical/C-8201",
            "mechanical/C-8202",
            "mechanical/C-8204",
            "mechanical/C-8008",
        ),
        formula=_formula,
    )
)
