"""mechanical/Z-8102 — pressure drop of a dilute phase pneumatic conveying section."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..piping.p124_gas_properties import SUTHERLAND_TABLE, sutherland_viscosity
from ..piping.p303_friction_factor import COLEBROOK, colebrook
from ._common import DILUTE, G, gas_density, scope_error

CALC_ID = "mechanical/Z-8102"


def _formula(v, ctx):
    bore = v["pipe_diameter"] / 1000.0
    density = gas_density(v["pressure"], v["temperature"])
    air, solids = v["air_mass_flow"] / 3600.0, v["solids_flow"] / 3.6
    speed = air / (density * math.pi / 4.0 * bore**2)
    loading, head = solids / air, density * speed**2 / 2.0
    factor = v["friction_factor"]
    if factor is None:
        if v["roughness"] is None:
            raise CalcError("missing_input", f"{CALC_ID}: give roughness or friction_factor.", hint="Either will do.")
        reynolds = density * speed * bore / sutherland_viscosity("air", v["temperature"] + 273.15)
        if reynolds < 4000.0:
            raise scope_error(CALC_ID, "the air does not flow turbulently.", "Check bore and air flow.")
        if v["roughness"] > 0.05 * v["pipe_diameter"]:
            raise scope_error(CALC_ID, "the wall is too rough for the friction relation.", "Give friction_factor.")
        factor = colebrook(reynolds, v["roughness"] / v["pipe_diameter"])
    parts = {
        "air_friction_drop": factor * v["length"] / bore * head,
        "solids_friction_drop": loading * v["solids_friction"] * v["length"] / bore * head,
        "acceleration_drop": 2.0 * v["starts"] * loading * v["speed_ratio"] * head,
        "lift_drop": loading * density * G * v["rise"] / v["speed_ratio"],
        "bend_drop": v["bends"] * v["bend_factor"] * (1.0 + loading) * head,
    }
    if v["rise"] > v["length"]:
        raise CalcError("invalid_value", f"{CALC_ID}: the pipe is shorter than its rise.", hint="Count both in length.")
    out = {name: x / 1000.0 for name, x in parts.items()}
    total = sum(out.values())
    out["pressure_drop"] = total
    out["air_speed"] = speed
    out["loading_ratio"] = loading
    out["air_friction_factor"] = factor
    out["relative_drop"] = total / v["pressure"]
    if total > 0.1 * v["pressure"]:
        ctx.warn("split_section", "The drop exceeds a tenth of the pressure: split the line into shorter sections.")
    if loading > 10.0:
        ctx.warn("dense", "A loading above 10 is no longer usual for the dilute phase.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pressure drop of a dilute phase pneumatic conveying section",
        version="1.0.0",
        summary="Pressure drop of a section of a dilute phase line as the sum of air friction, solids friction, acceleration of the material, lift and bends, at the mean pressure of the section.",
        keywords=(
            "pneumatic conveying pressure drop",
            "dilute phase",
            "solids friction factor",
            "acceleration pressure drop",
            "bend pressure drop",
            "气力输送压降",
            "稀相压降",
            "附加压降",
            "加速压降",
            "弯头压降",
        ),
        inputs=(
            Param(
                "solids_flow",
                "Mass flow of the material.",
                unit="t/h",
                symbol="Q_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "air_mass_flow",
                "Mass flow of the air.",
                unit="kg/h",
                symbol="Q_g",
                hard_min=0.0,
                hard_min_exclusive=True,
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
                "length",
                "Length of the pipe in the section, level and rising parts together.",
                unit="m",
                symbol="L",
                hard_min=0.0,
            ),
            Param(
                "pressure",
                "Mean absolute pressure in the section.",
                unit="kPa",
                symbol="p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "temperature",
                "Temperature of the air in the pipe.",
                unit="degC",
                symbol="T",
                required=False,
                default=20.0,
                default_reason="usual room temperature",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "solids_friction",
                "Friction factor of the material, from tests or a running plant.",
                symbol="λ_Z",
                hard_min=0.0,
            ),
            Param(
                "speed_ratio",
                "Speed of the particles over that of the air.",
                symbol="c",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "rise",
                "Height that the section climbs.",
                unit="m",
                symbol="H",
                required=False,
                default=0.0,
                default_reason="level pipe",
                hard_min=0.0,
            ),
            Param(
                "bends",
                "Number of bends.",
                symbol="n",
                required=False,
                default=0.0,
                default_reason="no bend",
                hard_min=0.0,
                whole=True,
            ),
            Param(
                "bend_factor",
                "Factor of one bend.",
                symbol="B",
                required=False,
                default=0.5,
                default_reason="long radius elbow, as in the lecture",
                hard_min=0.0,
            ),
            Param(
                "starts",
                "How often the material is brought up to speed in this section.",
                symbol="z",
                required=False,
                default=1.0,
                default_reason="once, behind the feeder",
                hard_min=0.0,
                whole=True,
            ),
            Param(
                "friction_factor",
                "Darcy friction factor of the air; left out, it follows from the roughness.",
                symbol="λ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "roughness",
                "Roughness of the pipe wall; needed without a friction factor.",
                unit="mm",
                symbol="k",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("pressure_drop", "Whole pressure drop of the section.", "kPa", "p_t"),
            Output("air_friction_drop", "Friction of the air.", "kPa", "p_L"),
            Output("solids_friction_drop", "Friction of the material.", "kPa", "p_Z"),
            Output("acceleration_drop", "Acceleration of the material.", "kPa", "p_B"),
            Output("lift_drop", "Lift of the material.", "kPa", "p_H"),
            Output("bend_drop", "Bends.", "kPa", "p_K"),
            Output("air_speed", "Air speed at the mean pressure.", "m/s", "v"),
            Output("loading_ratio", "Mass flow of material over that of air.", "1", "μ"),
            Output("air_friction_factor", "Darcy friction factor used.", "1", "λ_g", intermediate=True),
            Output("relative_drop", "Pressure drop over the mean pressure.", "1", "r_p"),
        ),
        formulas=(
            "p_L = λ·L/D·ρ_g·v²/2, p_Z = μ·λ_Z·L/D·ρ_g·v²/2",
            "p_B = z·μ·ρ_g·v·c·v, p_H = μ·ρ_g·g·H/c",
            "p_K = n·B·(1 + μ)·ρ_g·v²/2",
        ),
        assumptions=(
            "Density and speed of the air are constant in the section, at its mean pressure.",
            "The particles move at a constant share of the air speed; their volume is neglected.",
            "The weight of the air itself in a riser is neglected.",
        ),
        limitations=(
            "The friction factor of the material decides the result and must come from tests or a running plant; no value is suggested here.",
            "The air expands along the line: work through a long line in sections, each at its own mean pressure.",
            "Not for dense phase, plugs or a speed below saltation.",
        ),
        sources=(
            DILUTE,
            COLEBROOK,
            SUTHERLAND_TABLE,
        ),
        related=(
            "mechanical/Z-8001",
            "mechanical/Z-8004",
            "mechanical/Z-8108",
            "mechanical/P-405",
        ),
        formula=_formula,
    )
)
