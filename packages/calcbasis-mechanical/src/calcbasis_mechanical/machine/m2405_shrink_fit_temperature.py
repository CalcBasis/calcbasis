"""mechanical/M-2405 — temperature needed to join a shrink fit without force."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/M-2405"

EXPANSION = Source(
    title="Joining a shrink fit: thermal expansion of bore and shaft",
    license_status="own_derivation",
    note="The hot bore must be larger than the shaft by the joining clearance: α_h·d·(t_h − t_0) = U + S + "
    "α_s·d·(t_s − t_0). Elementary linear expansion.",
)


def _formula(v, ctx):
    d, room = v["joint_diameter"], v["room_temperature"]
    gap = (v["max_interference"] + v["joining_clearance"]) * 1e-3 / d  # relative widening needed
    hub, shaft = v["hub_expansion_coefficient"], v["shaft_expansion_coefficient"]
    cold = v["shaft_temperature"] if v["shaft_temperature"] is not None else room
    needed = room + (gap + shaft * (cold - room)) / hub
    out = {"hub_temperature": needed, "hub_heating": needed - room, "bore_growth": hub * d * (needed - room) * 1e3}
    limit = v["max_hub_temperature"]
    if limit is not None:
        if limit <= room:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: max_hub_temperature is not above room temperature.",
                hint="Give the temperature the hub may reach without losing strength or hardness.",
            )
        out["shaft_temperature_at_limit"] = room - (gap - hub * (limit - room)) / shaft
        if needed > limit:
            ctx.warn(
                "hub_too_hot",
                f"The hub would need {needed:.0f} °C, above the limit of {limit:g} °C. Cool the shaft to "
                f"{out['shaft_temperature_at_limit']:.0f} °C as well, or choose a looser fit.",
            )
    return out


def _alpha(name: str, text: str, symbol: str) -> Param:
    return Param(
        name,
        text,
        unit="1/K",
        symbol=symbol,
        hard_min=0.0,
        hard_min_exclusive=True,
        hard_max=1e-4,
        soft_min=5e-6,
        soft_max=3e-5,
        range_reason="structural metals lie between about 5e-6 and 3e-5 1/K",
    )


def _temperature(name: str, text: str, symbol: str) -> Param:
    return Param(
        name, text, unit="degC", symbol=symbol, required=False, hard_min=-273.15, hard_max=1000.0
    )  # fmt: skip


register(
    Calculation(
        id=CALC_ID,
        name="Shrink fit: temperature to heat the hub or cool the shaft",
        version="1.0.0",
        summary=(
            "Temperature to which a hub has to be heated so that it slides over the shaft with a given clearance, "
            "with the shaft at room temperature or cooled, and the shaft temperature needed when the hub must not "
            "get hotter than a limit."
        ),
        keywords=(
            "shrink fit temperature",
            "heating a hub",
            "bearing heating temperature",
            "cooling the shaft",
            "liquid nitrogen fitting",
            "joining clearance",
            "热装温度",
            "加热温度",
            "冷装",
            "液氮冷装",
            "装配间隙",
            "过盈配合",
        ),
        inputs=(
            Param(
                "joint_diameter",
                "Nominal diameter of the joint.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "max_interference",
                "Largest interference of the fit, on the diameter.",
                unit="um",
                symbol="U",
                hard_min=0.0,
            ),
            Param(
                "joining_clearance",
                "Clearance wanted while the parts are put together, on the diameter.",
                unit="um",
                symbol="S",
                hard_min=0.0,
            ),
            _alpha("hub_expansion_coefficient", "Linear expansion coefficient of the hub.", "α_h"),
            _alpha("shaft_expansion_coefficient", "Linear expansion coefficient of the shaft.", "α_s"),
            Param(
                "room_temperature",
                "Temperature at which the interference was measured.",
                unit="degC",
                symbol="t_0",
                default=20.0,
                default_reason="reference temperature of the ISO system of limits and fits",
                hard_min=-50.0,
                hard_max=100.0,
            ),
            _temperature("shaft_temperature", "Temperature of a cooled shaft; room temperature if left out.", "t_s"),
            _temperature("max_hub_temperature", "Highest temperature the hub may reach (optional).", "t_lim"),
        ),
        outputs=(
            Output("hub_temperature", "Temperature the hub needs.", "degC", "t_h"),
            Output("hub_heating", "Rise above room temperature.", "delta_degC", "Δt"),
            Output("bore_growth", "Growth of the hub bore.", "um", "Δd"),
            Output(
                "shaft_temperature_at_limit", "Shaft temperature needed with the hub at its limit.", "degC", "t_s,req"
            ),
        ),
        formulas=(
            "t_h = t_0 + [(U + S)/d + α_s·(t_s − t_0)]/α_h",
            "Δd = α_h·d·(t_h − t_0)",
            "t_s,req = t_0 − [(U + S)/d − α_h·(t_lim − t_0)]/α_s",
        ),
        assumptions=(
            "Hub and shaft each have one uniform temperature at the moment of joining.",
            "The expansion coefficients are mean values for the temperature range. Below −50 °C they are clearly "
            "smaller than at room temperature.",
        ),
        limitations=(
            "Heat lost on the way from the oven to the shaft is not included; allow for it in the clearance.",
            "Whether the material stands the temperature (tempering, hardness, seals and grease of a bearing) has to "
            "be checked separately.",
        ),
        sources=(EXPANSION,),
        related=("mechanical/M-2401", "mechanical/M-1014", "mechanical/M-1003"),
        formula=_formula,
    )
)
