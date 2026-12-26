"""mechanical/Z-8004 — saltation velocity in horizontal pneumatic conveying (Rizk)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import SALTATION, G, one_of

CALC_ID = "mechanical/Z-8004"


def _formula(v, ctx):
    one_of(CALC_ID, v, ("solids_flow", "loading"))
    size, bore = v["particle_size"], v["pipe_diameter"] / 1000.0
    power, shift = 1.1 * size + 2.5, 1.44 * size + 1.96
    wave, section = math.sqrt(G * bore), math.pi / 4.0 * bore**2
    density, flow = v["air_density"], v["solids_flow"]
    if flow is not None:
        if density is None:
            raise CalcError("missing_input", f"{CALC_ID}: the flow needs air_density.", hint="Or give the loading.")
        flow /= 3.6
        # loading times Froude number does not depend on the speed
        product = flow / (density * section * wave)
        froude = math.exp((math.log(product) + shift * math.log(10.0)) / (power + 1.0))
        loading = product / froude
    else:
        loading = v["loading"]
        froude = math.exp((math.log(loading) + shift * math.log(10.0)) / power)
    speed = froude * wave
    out = {
        "saltation_speed": speed,
        "conveying_speed": v["margin"] * speed,
        "loading_at_saltation": loading,
        "froude_number": froude,
        "exponent": power,
        "size_factor": shift,
    }
    if flow is not None:
        air = density * section * v["margin"] * speed
        out["air_mass_flow"] = 3600.0 * air
        out["loading_ratio"] = flow / air
    if v["margin"] < 1.0:
        ctx.warn("settles", "The chosen speed lies below the saltation speed: material settles in the pipe.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Saltation velocity in horizontal pneumatic conveying (Rizk)",
        version="1.0.0",
        summary="Air speed at which conveyed particles begin to settle in a horizontal pipe, after Rizk, from particle size, pipe bore and material flow, with the air speed and air flow for a chosen margin.",
        keywords=(
            "saltation velocity",
            "Rizk",
            "minimum conveying velocity",
            "dilute phase",
            "particles settle in pipe",
            "跳跃速度",
            "沉积速度",
            "最小输送气速",
            "稀相输送",
            "颗粒沉积",
        ),
        inputs=(
            Param(
                "particle_size",
                "Mean particle size.",
                unit="mm",
                symbol="d_p",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=50.0,
            ),
            Param(
                "pipe_diameter",
                "Inner diameter of the pipe.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "solids_flow",
                "Mass flow of the material. Give this with the air density, or give the loading.",
                unit="t/h",
                symbol="Q_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "loading",
                "Mass flow of material over mass flow of air.",
                symbol="μ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "air_density",
                "Density of the air at this place.",
                unit="kg/m**3",
                symbol="ρ_g",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "margin",
                "Chosen air speed over the saltation speed.",
                symbol="f",
                required=False,
                default=1.0,
                default_reason="no margin",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("saltation_speed", "Air speed at which particles begin to settle.", "m/s", "v_s"),
            Output("conveying_speed", "Air speed with the margin.", "m/s", "v"),
            Output("loading_at_saltation", "Loading at the saltation speed.", "1", "μ_s"),
            Output("air_mass_flow", "Mass flow of air at the chosen speed.", "kg/h", "Q_g"),
            Output("loading_ratio", "Loading at the chosen speed.", "1", "μ_1"),
            Output("froude_number", "Saltation speed over √(g·D).", "1", "Fr"),
            Output("exponent", "Exponent of the Froude number.", "1", "κ", intermediate=True),
            Output("size_factor", "Exponent of ten.", "1", "δ", intermediate=True),
        ),
        formulas=(
            "μ = 10^(−δ)·(v_s/√(g·D))^κ",
            "κ = 1.1·d_p + 2.5, δ = 1.44·d_p + 1.96",
            "μ = Q_s/(ρ_g·v·π·D²/4)",
        ),
        assumptions=(
            "Dilute phase in a horizontal pipe.",
            "With a given flow the loading falls as the speed rises; both are solved together.",
        ),
        limitations=(
            "The relation works well for plastic pellets. Fine and cohesive powders settle at higher speeds than it gives.",
            "It covers horizontal pipes only: vertical pipes choke at another speed.",
            "The margin is your choice; no value is suggested here.",
        ),
        sources=(SALTATION,),
        related=(
            "mechanical/Z-8001",
            "mechanical/Z-8102",
            "mechanical/Z-8108",
            "mechanical/Q-6110",
        ),
        formula=_formula,
    )
)
