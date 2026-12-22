"""mechanical/M-1419 — flash temperature of a sliding line contact."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive

CALC_ID = "mechanical/M-1419"
# Largest value of ∫q dt'/√(π·(t − t')) in the contact, made dimensionless with (heat per length)/√(2·b).
HERTZ_FACTOR = 1.1115483835  # heat follows the Hertz pressure
UNIFORM_FACTOR = 2.0 / math.sqrt(math.pi)  # heat spread evenly
FLASH = Source(
    title="Fast heat source on a half-space, after Blok",
    license_status="own_derivation",
    note="A surface that runs quickly through the contact takes up heat like a thick wall, straight inwards: "
    "T(t) = ∫ q(t')/√(π·k·ρ·c·(t − t')) dt'. With the heat spread like the Hertz pressure the largest value is 1.112 times the heat per length "
    "over √(k·ρ·c·v·2·b). The heat splits between the bodies so that both reach the same largest temperature.",
)


def _formula(v, ctx):
    v1, v2 = v["speed_1"], v["speed_2"]
    slide = abs(v1 - v2)
    if slide == 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the surfaces do not slide on each other.",
            hint="Give the speeds of both surfaces against the contact. One of them may be zero.",
        )
    k1, r1, c1 = v["conductivity_1"], v["density_1"], v["heat_capacity_1"]
    k2, r2, c2 = (
        v[f"{name}_1"] if v[f"{name}_2"] is None else v[f"{name}_2"]
        for name in ("conductivity", "density", "heat_capacity")
    )
    b = v["half_width"] / 1e3
    heat = v["friction_coefficient"] * v["line_load"] * 1e3 * slide  # W per m of contact length
    take_1, take_2 = math.sqrt(k1 * r1 * c1 * abs(v1)), math.sqrt(k2 * r2 * c2 * abs(v2))
    factor = HERTZ_FACTOR if v["heat_shape"] == "hertz" else UNIFORM_FACTOR
    flash = factor * heat / ((take_1 + take_2) * math.sqrt(2.0 * b))
    peclet = [abs(speed) * b * r * c / k for speed, k, r, c in ((v1, k1, r1, c1), (v2, k2, r2, c2)) if speed]
    out = {
        "flash_temperature": flash,
        "contact_temperature": v["bulk_temperature"] + flash,
        "heat_per_length": heat / 1e3,
        "heat_share_1": 100.0 * take_1 / (take_1 + take_2),
        "peclet_number": min(peclet),
        "sliding_speed": slide,
    }
    if v["temperature_limit"] is not None:
        room = v["temperature_limit"] - v["bulk_temperature"]
        if room <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the parts are already hotter than temperature_limit.",
                hint="temperature_limit has to be above bulk_temperature.",
            )
        out["load_reserve"] = room / flash
        if flash > room * (1.0 + 1e-9):
            ctx.warn("too_hot", "The contact gets hotter than the limit. Lower the friction, the load or the sliding.")
    if min(peclet) < 5.0:
        ctx.warn(
            "slow_surface",
            "A surface moves so slowly that heat also spreads along it. The true temperature is lower than calculated.",
        )
    if v1 * v2 < 0.0:
        ctx.warn(
            "opposite_motion",
            "The surfaces run against each other; their hottest places are at opposite ends of the contact.",
        )
    return out


def _body(number: int, what: str) -> tuple[Param, ...]:
    first = number == 1
    tail = "" if first else " Left out: as body 1."
    return (
        positive(
            f"conductivity_{number}", f"Heat conductivity of {what}.{tail}", "W/(m*K)", f"k_{number}", required=first
        ),
        positive(f"density_{number}", f"Density of {what}.{tail}", "kg/m**3", f"ρ_{number}", required=first),
        positive(
            f"heat_capacity_{number}", f"Heat capacity of {what}.{tail}", "J/(kg*K)", f"c_{number}", required=first
        ),
    )


register(
    Calculation(
        id=CALC_ID,
        name="Flash temperature in a sliding contact (Blok)",
        version="1.0.0",
        summary="Short temperature peak of a line contact that rolls and slides, such as gear teeth, cams and rollers, how the friction heat "
        "splits between the bodies, and the load that a temperature limit allows.",
        keywords=(
            "flash temperature",
            "blok",
            "contact temperature",
            "scuffing temperature",
            "frictional heating",
            "peclet number",
            "闪温",
            "接触闪温",
            "胶合温度",
            "接触温度",
            "摩擦温升",
            "布洛克",
        ),
        inputs=(
            positive("friction_coefficient", "Friction coefficient in the contact.", None, "μ", hard_max=2.0),
            positive("line_load", "Load per length of the contact.", "N/mm", "w"),
            positive(
                "half_width", "Half of the contact width in the direction of motion, from mechanical/M-1401.", "mm", "b"
            ),
            Param("speed_1", "Speed of surface 1 through the contact.", unit="m/s", symbol="v_1"),
            Param(
                "speed_2",
                "Speed of surface 2 through the contact, with its sign. Zero for a resting body.",
                unit="m/s",
                symbol="v_2",
            ),
            *_body(1, "body 1"),
            *_body(2, "body 2"),
            Param("bulk_temperature", "Temperature of the bodies before the contact.", unit="degC", symbol="t_M"),
            Param(
                "heat_shape",
                "How the heat is spread over the contact: hertz as the Hertz pressure, uniform evenly.",
                kind="choice",
                symbol="shape",
                choices=("hertz", "uniform"),
                default="hertz",
                default_reason="elastic contact",
            ),
            Param(
                "temperature_limit",
                "Highest contact temperature that oil and material stand.",
                unit="degC",
                symbol="t_lim",
                required=False,
            ),
        ),
        outputs=(
            Output("flash_temperature", "Rise of the temperature in the contact.", "delta_degC", "Δ t_f"),
            Output("contact_temperature", "Highest temperature in the contact.", "degC", "t_c"),
            Output("load_reserve", "Allowed rise over the calculated rise.", "1", "S"),
            Output("heat_share_1", "Share of the heat that goes into body 1.", "percent", "q_1"),
            Output("heat_per_length", "Friction heat per length of the contact.", "W/mm", "Q"),
            Output("sliding_speed", "Sliding speed.", "m/s", "v_s"),
            Output("peclet_number", "Smaller Peclet number of the moving bodies.", "1", "Pe"),
        ),
        formulas=(
            "v_s = |v_1 − v_2|, Q = μ·w·v_s",
            "B_1 = √(k_1·ρ_1·c_1), B_2 = √(k_2·ρ_2·c_2)",
            "Δt_f = X·Q/[(B_1·√|v_1| + B_2·√|v_2|)·√(2·b)], X = 1.112 (Hertz) or 2/√π (even)",
            "t_c = t_M + Δt_f, q_1 = B_1·√|v_1|/(B_1·√|v_1| + B_2·√|v_2|)",
            "S = (t_lim − t_M)/Δt_f, Pe = min(|v|·b·ρ·c/k)",
        ),
        assumptions=(
            "The contact is a long band; the heat arises only in the surfaces.",
            "Heat flows straight into the bodies while a point is in the contact.",
            "A resting body takes no heat, which puts the temperature on the safe side.",
        ),
        limitations=(
            "The friction coefficient decides the result and is hard to know. Take it from a test or a rating standard.",
            "Limits for scuffing depend on oil and steel; they are not part of this calculation.",
        ),
        sources=(FLASH,),
        related=("mechanical/M-1401", "mechanical/M-1403", "mechanical/M-1421"),
        formula=_formula,
    )
)
