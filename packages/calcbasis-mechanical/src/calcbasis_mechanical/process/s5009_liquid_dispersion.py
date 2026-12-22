"""mechanical/S-5009 — drop size of a liquid dispersed in a stirred tank."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import DROP_SIZE, MECHANICS, positive

CALC_ID = "mechanical/S-5009"

COEFFICIENT = 0.053


def _formula(v, ctx):
    d, rho = v["impeller_diameter"] / 1000.0, v["continuous_density"]
    tension, speed = v["interfacial_tension"] / 1000.0, v["speed"] / 60.0
    weber = rho * speed**2 * d**3 / tension
    size = COEFFICIENT * d * weber**-0.6
    re = rho * speed * d**2 / (v["continuous_viscosity"] / 1000.0)
    if re < 1e4:
        ctx.warn(
            "not_turbulent", f"The Reynolds number is {re:.3g}. The formula needs turbulent flow, above about 10,000."
        )
    out = {
        "drop_size": size * 1e6,
        "smaller_size": size * 1e6 / 2.0,
        "greater_size": size * 1e6 * 2.0,
        "weber": weber,
        "reynolds": re,
        "tip_speed": math.pi * speed * d,
    }
    if v["dispersed_share"] > 0.0:
        out["interfacial_area"] = 6.0 * v["dispersed_share"] / size
        if v["dispersed_share"] > 0.01:
            ctx.warn("not_dilute", "Drops merge again when there are many of them: expect larger drops than shown.")
    if v["wanted_drop_size"] is not None:
        out["wanted_speed"] = 60.0 * speed * (size * 1e6 / v["wanted_drop_size"]) ** (5.0 / 6.0)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Drop size of a liquid dispersed in a stirred tank",
        version="1.0.0",
        summary=(
            "Mean size of the drops when a disc turbine stirs a little of one liquid into another, from the Weber "
            "number of the impeller. With the speed for a wanted size and the surface of the drops."
        ),
        keywords=(
            "droplet size stirred tank",
            "liquid-liquid dispersion",
            "Sauter mean diameter impeller",
            "impeller Weber number",
            "emulsion drop size",
            "interfacial area",
            "液液分散",
            "液滴直径",
            "搅拌韦伯数",
            "索特平均直径",
            "乳化液滴",
            "分散相界面积",
        ),
        inputs=(
            positive(
                "impeller_diameter", "Diameter of the disc (Rushton) turbine, about a third of the tank.", "mm", "D"
            ),
            positive("speed", "Speed of the impeller.", "rpm", "N"),
            positive("continuous_density", "Density of the liquid that surrounds the drops.", "kg/m**3", "ρ_c"),
            positive("continuous_viscosity", "Dynamic viscosity of that liquid.", "mPa*s", "μ_c"),
            positive(
                "interfacial_tension",
                "Tension of the interface between the two liquids. It is not the surface tension against air.",
                "mN/m",
                "σ",
            ),
            Param(
                "dispersed_share",
                "Volume share of the drops, for their surface. The formula holds for very small shares.",
                symbol="φ",
                hard_min=0.0,
                hard_max=1.0,
                required=False,
                default=0.0,
                default_reason="very dilute",
            ),
            positive(
                "wanted_drop_size", "Mean drop size that you want, to get the speed.", "um", "d_w", required=False
            ),
        ),
        outputs=(
            Output("drop_size", "Mean (Sauter) diameter of the drops.", "um", "d_32"),
            Output("smaller_size", "Lower end of the scatter of the formula.", "um", "d_1"),
            Output("greater_size", "Upper end of the scatter of the formula.", "um", "d_2"),
            Output("weber", "Weber number of the impeller.", "1", "We"),
            Output("reynolds", "Reynolds number of the impeller.", "1", "Re"),
            Output("tip_speed", "Speed of the blade tips.", "m/s", "u_t"),
            Output("interfacial_area", "Surface of the drops per volume of the mixture.", "m**2/m**3", "a"),
            Output("wanted_speed", "Speed for the wanted drop size.", "rpm", "N_w"),
        ),
        formulas=(
            "We = ρ_c·N²·D³/σ",
            "d_32 = 0.053·D·We^(−3/5)",
            "d_1 = d_32/2, d_2 = 2·d_32",
            "Re = ρ_c·N·D²/μ_c, u_t = π·N·D",
            "a = 6·φ/d_32",
            "N_w = N·(d_32/d_w)^(5/6)",
        ),
        assumptions=(
            (
                "Turbulent flow in a tank with baffles, a disc turbine, and enough time for the drops to reach "
                "their final size."
            ),
            ("Thin liquids and so few drops that they hardly meet and merge."),
        ),
        limitations=(
            (
                "The authors who use the formula state a scatter of a factor of 2. In their test it gave 72 µm "
                "where 48 µm were measured."
            ),
            ("A viscous drop, an emulsifier that builds up on the surface, or many drops change the size; test it."),
            ("It does not say whether the speed is high enough to draw all of the second liquid in."),
        ),
        sources=(
            DROP_SIZE,
            MECHANICS,
        ),
        related=(
            "mechanical/S-5001",
            "mechanical/S-5005",
            "mechanical/S-3001",
        ),
        formula=_formula,
    )
)
