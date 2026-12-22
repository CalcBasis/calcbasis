"""mechanical/M-8208 — face pressure, pv value and heat of a mechanical seal."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-8208"
FACES = Source(
    title="Balance of forces on the sliding ring of a mechanical seal",
    license_status="own_derivation",
    note="The fluid presses on the back of the ring from the pressurised edge to the balance diameter and the springs press on top of it. In the "
    "gap the pressure falls from edge to edge; the film carries the share λ of it. The faces carry the rest.",
)


def _formula(v, ctx):
    outer, inner, line = v["face_outer_diameter"], v["face_inner_diameter"], v["balance_diameter"]
    if outer <= inner:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the face has no width.",
            hint="face_outer_diameter has to be larger than face_inner_diameter.",
        )
    area = math.pi / 4.0 * (outer**2 - inner**2)
    outside = v["pressure_side"] == "outside"
    ratio = (outer**2 - line**2 if outside else line**2 - inner**2) / (outer**2 - inner**2)
    if ratio <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: with this balance diameter the fluid pulls the faces apart.",
            hint="For pressure from outside balance_diameter has to be smaller than face_outer_diameter, from inside larger than face_inner_diameter.",
        )
    spring = v["spring_force"] / area
    face = v["pressure"] * (ratio - v["film_factor"]) + spring
    mean = (outer + inner) / 2.0
    speed = math.pi * mean * v["speed"] / 6e4
    out = {
        "balance_ratio": ratio,
        "face_pressure": face,
        "spring_pressure": spring,
        "face_area": area,
        "sliding_speed": speed,
        "sealed_pv": v["pressure"] * speed,
        "closing_force": (v["pressure"] * ratio + spring) * area,
    }
    if face <= 0.0:
        ctx.warn("faces_open", "The film carries more than the closing force. The faces open and the seal leaks.")
        return out
    power = v["friction_coefficient"] * face * area * speed
    out["face_pv"] = face * speed
    out["friction_power"] = power / 1e3
    out["friction_torque"] = v["friction_coefficient"] * face * area * mean / 2e3
    if v["allowable_pv"] is not None:
        out["utilization"] = out["face_pv"] / v["allowable_pv"]
        if out["utilization"] > 1.0 + 1e-9:
            ctx.warn(
                "pv_too_high",
                "The pv value is above the allowable one. Lower the balance ratio or choose other face materials.",
            )
    if v["flush_temperature_rise"] is not None:
        out["flush_flow"] = power / (v["flush_density"] * v["flush_heat_capacity"] * v["flush_temperature_rise"]) * 6e4
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Mechanical seal: balance ratio, face pressure and pv",
        version="1.0.0",
        summary="Balance ratio, face pressure, pv value, friction power and flush flow of a mechanical seal, for pressure from outside or "
        "inside.",
        keywords=(
            "mechanical seal",
            "balance ratio",
            "seal face pressure",
            "seal pv value",
            "seal friction power",
            "seal flush flow",
            "机械密封",
            "平衡比",
            "端面比压",
            "密封 pv 值",
            "密封摩擦功率",
            "冲洗量",
        ),
        inputs=(
            positive("face_outer_diameter", "Outside diameter of the narrow face.", "mm", "d_a"),
            positive("face_inner_diameter", "Inside diameter of the narrow face.", "mm", "d_i"),
            positive("balance_diameter", "Diameter on which the secondary seal of the sliding ring sits.", "mm", "d_h"),
            Param(
                "pressure",
                "Sealed pressure above the pressure on the other side.",
                unit="MPa",
                symbol="p",
                hard_min=0.0,
            ),
            Param("spring_force", "Force of all springs at working length.", unit="N", symbol="F_s", hard_min=0.0),
            positive("speed", "Speed of the shaft.", "rpm", "n"),
            Param(
                "friction_coefficient",
                "Friction coefficient of the faces, from the seal maker.",
                symbol="μ",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "pressure_side",
                "Side of the face on which the sealed fluid stands.",
                kind="choice",
                choices=("outside", "inside"),
                default="outside",
                default_reason="usual for pumps",
            ),
            Param(
                "film_factor",
                "Mean pressure in the gap over sealed pressure.",
                symbol="λ",
                default=0.5,
                default_reason="straight pressure drop across a parallel gap with a liquid",
                hard_min=0.0,
                hard_max=1.0,
            ),
            optional("allowable_pv", "Allowable pv value of the pair of faces.", "MPa*m/s", "pv_zul"),
            optional("flush_temperature_rise", "Allowed temperature rise of the flush.", "delta_degC", "Δt"),
            positive(
                "flush_density",
                "Density of the flush.",
                "kg/m**3",
                "ρ",
                required=False,
                default=1000.0,
                default_reason="water",
            ),
            positive(
                "flush_heat_capacity",
                "Specific heat of the flush.",
                "J/(kg*K)",
                "c",
                required=False,
                default=4190.0,
                default_reason="water",
            ),
        ),
        outputs=(
            Output(
                "balance_ratio",
                "Share of the face area on which the fluid closes; below 1 the seal is balanced.",
                "1",
                "k",
            ),
            Output("face_pressure", "Pressure that the solid faces carry.", "MPa", "p_f"),
            Output("face_pv", "Face pressure times sliding speed.", "MPa*m/s", "pv"),
            Output("utilization", "pv value over allowable value.", "1", "u"),
            Output("friction_power", "Heat made by the faces.", "kW", "P"),
            Output("friction_torque", "Friction torque of the faces.", "N*m", "M"),
            Output("flush_flow", "Flush that carries the heat away.", "L/min", "Q"),
            Output("sliding_speed", "Speed on the mean diameter.", "m/s", "v"),
            Output("spring_pressure", "Spring force over face area.", "MPa", "p_s"),
            Output("sealed_pv", "Sealed pressure times sliding speed.", "MPa*m/s", "pv_0"),
            Output("closing_force", "Force of fluid and springs on the ring.", "N", "F_c"),
            Output("face_area", "Area of the face.", "mm**2", "A"),
        ),
        formulas=(
            "A = π·(d_a² − d_i²)/4, p_s = F_s/A",
            "outside: k = (d_a² − d_h²)/(d_a² − d_i²); inside: k = (d_h² − d_i²)/(d_a² − d_i²)",
            "p_f = p·(k − λ) + p_s, F_c = (p·k + p_s)·A",
            "d_m = (d_a + d_i)/2, v = π·d_m·n, pv = p_f·v",
            "P = μ·p_f·A·v, M = μ·p_f·A·d_m/2, Q = P/(ρ·c·Δt)",
        ),
        assumptions=(
            "The faces stay flat and parallel.",
            "The friction of the secondary seal is small.",
        ),
        limitations=(
            "Faces cone by heat and pressure; that changes the film factor and with it the face pressure.",
            "Fluids that boil in the gap can open the faces. Keep a distance from the vapour pressure.",
            "Friction and allowable pv differ much between materials and makers; none are stored here.",
        ),
        sources=(FACES,),
        related=("mechanical/M-8210", "mechanical/M-3404", "mechanical/M-1418"),
        formula=_formula,
    )
)
