"""mechanical/M-8207 — friction, heat and lip temperature of a rotary shaft seal."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._drive import exactly_one, positive
from ._strength import need, optional

CALC_ID = "mechanical/M-8207"
LIP = Source(
    title="Line load and friction of a lip on a turning shaft",
    license_status="own_derivation",
    note="A garter spring with the pull F_g presses with F_g/r per length on the shaft. Pressure of the oil presses the lip on over its axial length. The friction force of the whole edge acts on the shaft radius.",
)
SHAFT_FIN = Source(
    title="Shaft as a long rod that carries the heat away to both sides",
    license_status="own_derivation",
    note="A long rod with the heat transfer coefficient h on its surface takes the heat √(h·π·d·k·π·d²/4) for each degree at its end.",
)


def _formula(v, ctx):
    d = v["shaft_diameter"]
    speed = math.pi * d * v["speed"] / 6e4
    line = v["lip_load"] + 2.0 * v["garter_force"] / d + v["pressure"] * v["lip_length"]
    whole = line * math.pi * d
    out = {"line_load": line, "radial_force": whole, "sliding_speed": speed}
    if exactly_one(CALC_ID, v, "friction_coefficient", "film_thickness") == "friction_coefficient":
        friction = v["friction_coefficient"]
        force = friction * whole
    else:
        need(CALC_ID, v, "the friction of the oil film", "contact_width", "viscosity")
        force = v["viscosity"] * 1e-3 * speed / (v["film_thickness"] * 1e-6) * math.pi * d * v["contact_width"] * 1e-6
        if whole > 0.0:
            out["friction_value"] = force / whole
    power = force * speed
    out.update(friction_force=force, friction_torque=force * d / 2e3, friction_power=power)
    if v["contact_width"] is not None:
        out["contact_pressure"] = line / v["contact_width"]
    out["specific_power"] = power / (math.pi * d)
    if v["oil_heat_transfer"] is not None or v["air_heat_transfer"] is not None:
        need(CALC_ID, v, "the lip temperature", "oil_heat_transfer", "air_heat_transfer")
        size = d / 1e3
        oil, air = (
            math.sqrt(h * math.pi * size * v["shaft_conductivity"] * math.pi * size**2 / 4.0)
            for h in (v["oil_heat_transfer"], v["air_heat_transfer"])
        )
        rise = power / (oil + air)
        out["temperature_rise"] = rise
        if v["oil_temperature"] is not None:
            room = v["oil_temperature"] if v["air_temperature"] is None else v["air_temperature"]
            rest = (oil * v["oil_temperature"] + air * room) / (oil + air)
            out["lip_temperature"] = rest + rise
            if v["allowable_temperature"] is not None:
                if out["lip_temperature"] > v["allowable_temperature"] + 1e-9:
                    ctx.warn("lip_too_hot", "The lip gets hotter than its material bears. It hardens and cracks.")
                if rise > 0.0 and v["allowable_temperature"] > rest:
                    # with a fixed friction coefficient the heat grows with the speed, with an oil film with its square
                    power_law = 1.0 if v["film_thickness"] is None else 0.5
                    out["allowable_speed"] = v["speed"] * ((v["allowable_temperature"] - rest) / rise) ** power_law
    if v["transmitted_power"] is not None:
        out["power_share"] = 100.0 * power / (1e3 * v["transmitted_power"])
    if v["pressure"] > 0.05:
        ctx.warn(
            "pressure_high",
            "Plain lip seals are made for hardly any pressure. Ask the maker, or take a seal with a short, supported lip.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rotary shaft seal: friction loss and lip temperature",
        version="1.0.0",
        summary="Radial force, friction torque and power loss of a rotary lip seal, from a friction coefficient or an oil film, and the temperature under the lip.",
        keywords=(
            "lip seal friction",
            "rotary shaft seal power loss",
            "oil seal friction torque",
            "radial shaft seal",
            "lip temperature",
            "garter spring force",
            "唇形密封",
            "油封摩擦",
            "旋转轴唇形密封圈",
            "油封功率损失",
            "唇口温度",
            "骨架油封",
        ),
        inputs=(
            positive("shaft_diameter", "Diameter of the shaft at the lip.", "mm", "d"),
            positive("speed", "Speed of the shaft.", "rpm", "n"),
            positive(
                "lip_load",
                "Radial force of the lip per length of edge, from its stretch alone or as measured with the spring.",
                "N/mm",
                "w_0",
            ),
            Param(
                "garter_force",
                "Pull in the garter spring when mounted, if it is not contained in lip_load.",
                unit="N",
                symbol="F_g",
                default=0.0,
                default_reason="contained in lip_load",
                hard_min=0.0,
            ),
            Param(
                "pressure",
                "Pressure of the oil over that of the air.",
                unit="MPa",
                symbol="p",
                default=0.0,
                default_reason="vented housing",
                hard_min=0.0,
            ),
            Param(
                "lip_length",
                "Axial length over which the pressure presses the lip on.",
                unit="mm",
                symbol="l_p",
                default=3.0,
                default_reason="common lip shapes",
                hard_min=0.0,
            ),
            Param(
                "friction_coefficient",
                "Friction coefficient at the lip. Give either this or film_thickness.",
                symbol="μ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=2.0,
            ),
            optional("film_thickness", "Thickness of the oil film under the lip.", "um", "h"),
            optional("contact_width", "Width of the worn edge on the shaft.", "mm", "b"),
            optional("viscosity", "Viscosity of the oil at the lip.", "mPa*s", "η"),
            optional(
                "oil_heat_transfer", "Heat transfer coefficient of the shaft on the oil side.", "W/(m**2*K)", "α_o"
            ),
            optional("air_heat_transfer", "Heat transfer coefficient on the air side.", "W/(m**2*K)", "α_a"),
            Param(
                "shaft_conductivity",
                "Thermal conductivity of the shaft.",
                unit="W/(m*K)",
                symbol="λ",
                default=45.0,
                default_reason="carbon steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("oil_temperature", "Temperature of the oil.", unit="degC", symbol="θ_o", required=False),
            Param(
                "air_temperature",
                "Temperature of the air. Left out, it is that of the oil.",
                unit="degC",
                symbol="θ_a",
                required=False,
            ),
            Param(
                "allowable_temperature",
                "Highest temperature of the lip material.",
                unit="degC",
                symbol="θ_zul",
                required=False,
            ),
            optional("transmitted_power", "Power that the shaft transmits.", "kW", "P_s"),
        ),
        outputs=(
            Output("friction_power", "Power lost at the lip.", "W", "P"),
            Output("friction_torque", "Friction torque.", "N*m", "T"),
            Output("friction_force", "Friction force around the shaft.", "N", "F_f"),
            Output("friction_value", "Friction coefficient that the oil film gives.", "1", "μ_f"),
            Output("line_load", "Radial force per length of edge with spring and pressure.", "N/mm", "w"),
            Output("radial_force", "Radial force of the whole edge.", "N", "F_r"),
            Output("contact_pressure", "Mean pressure under the edge.", "MPa", "p_c"),
            Output("sliding_speed", "Sliding speed.", "m/s", "v"),
            Output("specific_power", "Power per length of edge.", "W/mm", "q"),
            Output("temperature_rise", "Temperature rise at the lip from friction.", "delta_degC", "Δ θ"),
            Output("lip_temperature", "Temperature of the shaft under the lip.", "degC", "θ_l"),
            Output("allowable_speed", "Speed at the highest temperature of the lip.", "rpm", "n_zul"),
            Output("power_share", "Loss over transmitted power.", "percent", "q_P"),
        ),
        formulas=(
            "w = w_0 + 2·F_g/d + p·l_p, F_r = π·d·w, v = π·d·n, p_c = w/b",
            "F_f = μ·F_r, or with an oil film F_f = η·v/h·π·d·b and μ_f = F_f/F_r",
            "P = F_f·v, T = F_f·d/2, q = P/(π·d)",
            "G_o = √(α_o·π·d·λ·π·d²/4), G_a in the same way with α_a, Δθ = P/(G_o + G_a)",
            "θ_l = (G_o·θ_o + G_a·θ_a)/(G_o + G_a) + Δθ",
            "n_zul = n·[(θ_zul − θ_l + Δθ)/Δθ]^k, k = 1, with an oil film 1/2",
        ),
        assumptions=(
            "All heat goes into the shaft, which is long to both sides; the rubber hardly conducts.",
            "The temperature is the same over the section of the shaft.",
            "Oil and air have the same temperature along the whole shaft.",
        ),
        limitations=(
            "The friction coefficient of lip seals changes a lot with speed, oil and wear. Take a measured value.",
            "The edge itself is hotter than the shaft under it.",
            "Limits of speed and pressure depend on the rubber and the shape of the seal; take them from the maker.",
        ),
        sources=(LIP, SHAFT_FIN),
        related=("mechanical/M-8208", "mechanical/M-8210", "mechanical/M-3201"),
        formula=_formula,
    )
)
