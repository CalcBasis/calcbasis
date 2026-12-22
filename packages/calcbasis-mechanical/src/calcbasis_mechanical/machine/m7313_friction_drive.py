"""mechanical/M-7313 — friction wheel drive."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import need, optional

CALC_ID = "mechanical/M-7313"
STATICS = Source(
    title="Two wheels pressed together, with Hertz line contact",
    license_status="own_derivation",
    note="The tangential force is limited by friction, F_t = μ·F_N. In V-grooves both flanks carry and the friction force grows by "
    "1/sin(φ/2). The line contact pressure √(F_N/(π·b·ρ·Σ(1 − ν²)/E)) is that of two parallel cylinders after Hertz, with the "
    "radius of one body negative for a wheel inside a ring.",
)


def _formula(v, ctx):
    first, second = v["driver_diameter"], v["driven_diameter"]
    inside = v["contact"] == "internal"
    if inside and second <= first:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the driving wheel does not fit into the ring.",
            hint="With contact = internal the driven part is the ring; driven_diameter is its inside diameter.",
        )
    mu = v["friction_coefficient"]
    if v["groove_angle"] is not None:
        mu /= math.sin(math.radians(v["groove_angle"]) / 2.0)
    force = 2e3 * v["driver_torque"] / first
    needed = v["safety_factor"] * force / mu
    normal = needed if v["contact_force"] is None else v["contact_force"]
    slip = v["creep"] / 100.0
    speed = v["driver_speed"] * first / second * (1.0 - slip)
    out = {
        "required_contact_force": needed,
        "tangential_force": force,
        "slip_safety": mu * normal / force,
        "driven_speed": speed,
        "speed_ratio": v["driver_speed"] / speed,
        "driven_torque": v["driver_torque"] * second / first,
        "centre_distance": (second - first) / 2.0 if inside else (first + second) / 2.0,
        "bearing_force": math.hypot(force, normal),
        "input_power": v["driver_torque"] * v["driver_speed"] * math.pi / 3e4,
        "surface_speed": math.pi * first * v["driver_speed"] / 6e4,
    }
    out["output_power"] = out["input_power"] * (1.0 - slip)
    if out["slip_safety"] < 1.0 - 1e-9:
        ctx.warn("drive_slips", "The contact force is too small; the wheels slip.")
    if v["width"] is not None:
        if v["groove_angle"] is not None:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the contact pressure is only given for smooth wheels.",
                hint="Leave out width, or groove_angle for a smooth wheel.",
            )
        out["line_load"] = normal / v["width"]
        need(CALC_ID, v, "the contact pressure", "driver_modulus", "driven_modulus")
        soft = (1.0 - v["driver_poisson_ratio"] ** 2) / v["driver_modulus"]
        soft += (1.0 - v["driven_poisson_ratio"] ** 2) / v["driven_modulus"]
        curve = 2.0 / first - 2.0 / second if inside else 2.0 / first + 2.0 / second
        out["contact_pressure"] = math.sqrt(out["line_load"] * curve / (math.pi * soft))
        if v["allowable_contact_pressure"] is not None:
            out["pressure_utilization"] = out["contact_pressure"] / v["allowable_contact_pressure"]
            if out["pressure_utilization"] > 1.0 + 1e-9:
                ctx.warn("contact_overloaded", "The contact pressure is above the allowable value.")
    return out


def _poisson(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, symbol=symbol, default=0.3, default_reason="metals", hard_min=0.0, hard_max=0.5)


register(
    Calculation(
        id=CALC_ID,
        name="Friction wheel drive",
        version="1.0.0",
        summary="Contact force, slip safety, speeds, bearing force and contact pressure of two wheels that drive each other by friction, "
        "smooth or with V-grooves.",
        keywords=(
            "friction wheel",
            "friction drive",
            "roller drive",
            "contact force to avoid slipping",
            "traction drive",
            "摩擦轮传动",
            "摩擦轮压紧力",
            "滚轮驱动",
            "槽形摩擦轮",
        ),
        inputs=(
            positive("driver_torque", "Torque of the driving wheel.", "N*m", "T_1"),
            positive("driver_speed", "Speed of the driving wheel.", "rpm", "n_1"),
            positive("driver_diameter", "Diameter of the driving wheel.", "mm", "d_1"),
            positive("driven_diameter", "Diameter of the driven wheel, or inside diameter of a ring.", "mm", "d_2"),
            Param(
                "contact",
                "external: two wheels side by side. internal: the driving wheel runs inside a ring.",
                kind="choice",
                choices=("external", "internal"),
                default="external",
                default_reason="the usual layout",
            ),
            positive("friction_coefficient", "Friction coefficient of the pair of materials.", None, "μ"),
            Param(
                "groove_angle",
                "Included angle of V-grooves. Leave out for smooth wheels.",
                unit="deg",
                symbol="φ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=180.0,
            ),
            Param(
                "safety_factor",
                "Safety against slipping.",
                symbol="S",
                default=1.0,
                default_reason="no margin",
                hard_min=1.0,
            ),
            optional(
                "contact_force", "Force that presses the wheels together. Left out: the required one.", "N", "F_N"
            ),
            Param(
                "creep",
                "Loss of speed by creep in the contact.",
                unit="percent",
                symbol="s",
                default=0.0,
                default_reason="no creep; rubber can reach a few percent",
                hard_min=0.0,
                hard_max=20.0,
            ),
            optional("width", "Width of the contact, for the pressure.", "mm", "b"),
            optional("driver_modulus", "Modulus of elasticity of the driving wheel.", "MPa", "E_1"),
            optional("driven_modulus", "Modulus of elasticity of the driven wheel.", "MPa", "E_2"),
            _poisson("driver_poisson_ratio", "Poisson's ratio of the driving wheel.", "ν_1"),
            _poisson("driven_poisson_ratio", "Poisson's ratio of the driven wheel.", "ν_2"),
            optional("allowable_contact_pressure", "Allowable contact pressure.", "MPa", "p_zul"),
        ),
        outputs=(
            Output("required_contact_force", "Contact force that carries the torque with the safety.", "N", "F_req"),
            Output("slip_safety", "Friction force over tangential force.", "1", "S_r"),
            Output("tangential_force", "Tangential force.", "N", "F_t"),
            Output("driven_speed", "Speed of the driven wheel.", "rpm", "n_2"),
            Output("speed_ratio", "Speed ratio with creep.", "1", "i"),
            Output("driven_torque", "Torque of the driven wheel.", "N*m", "T_2"),
            Output("input_power", "Power of the driving wheel.", "kW", "P_1"),
            Output("output_power", "Power of the driven wheel.", "kW", "P_2"),
            Output("bearing_force", "Force on the bearings of each shaft.", "N", "F_L"),
            Output("centre_distance", "Centre distance.", "mm", "a"),
            Output("surface_speed", "Surface speed of the driving wheel.", "m/s", "v"),
            Output("line_load", "Contact force per width.", "N/mm", "w"),
            Output("contact_pressure", "Largest contact pressure.", "MPa", "p_0"),
            Output("pressure_utilization", "Contact pressure over allowable value.", "1", "u_p"),
        ),
        formulas=(
            "F_t = 2·T_1/d_1, μ_e = μ/sin(φ/2), smooth μ_e = μ",
            "F_req = S·F_t/μ_e, S_r = μ_e·F_N/F_t",
            "n_2 = n_1·d_1/d_2·(1 − s), i = n_1/n_2, T_2 = T_1·d_2/d_1",
            "a = (d_1 + d_2)/2, internal (d_2 − d_1)/2",
            "F_L = √(F_N² + F_t²), P_1 = π·n_1·T_1/30, P_2 = P_1·(1 − s)",
            "p_0 = √(F_N/(π·b)·(2/d_1 ± 2/d_2)/((1 − ν_1²)/E_1 + (1 − ν_2²)/E_2))",
        ),
        assumptions=(
            "The wheels are clean and touch over the full width.",
            "The rolling loss of soft wheels is not counted.",
        ),
        limitations=(
            "Oil, water and dust lower the friction; use a value for the worst state.",
            "Rubber is soft and changes its shape; its contact pressure is only a rough value.",
            "Wear and heating are not included.",
        ),
        sources=(STATICS,),
        related=("mechanical/M-1402", "mechanical/M-7103", "mechanical/M-6003"),
        formula=_formula,
    )
)
