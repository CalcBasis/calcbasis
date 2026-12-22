"""mechanical/S-6003 — dimensions of a standard cyclone."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import CYCLONE_RATIOS, CYCLONE_RATIOS_2, CYCLONE_SLIDES, CYCLONE_VELOCITY, positive

CALC_ID = "mechanical/S-6003"

# inlet height, inlet width, outlet diameter, outlet depth, body length, cone length and dust outlet over the diameter
PROPORTIONS = {
    "stairmand_high_efficiency": (0.5, 0.2, 0.5, 0.5, 1.5, 2.5, 0.375),
    "swift_high_efficiency": (0.44, 0.21, 0.4, 0.5, 1.4, 2.5, 0.4),
    "lapple_general": (0.5, 0.25, 0.5, 0.625, 2.0, 2.0, 0.25),
    "swift_general": (0.5, 0.25, 0.5, 0.6, 1.75, 2.0, 0.4),
    "stairmand_high_throughput": (0.75, 0.375, 0.75, 0.875, 1.5, 2.5, 0.375),
    "swift_high_throughput": (0.8, 0.35, 0.75, 0.85, 1.7, 2.0, 0.4),
}


def _formula(v, ctx):
    a, b, outlet, depth, body, cone, dust = PROPORTIONS[v["cyclone_type"]]
    flow = v["gas_flow"] / 3600.0 / v["cyclones"]
    if v["body_diameter"] is None:
        d = math.sqrt(flow / (v["inlet_velocity"] * a * b))
    else:
        d = v["body_diameter"] / 1000.0
    speed = flow / (a * b * d**2)
    if not 10.0 <= speed <= 30.0:
        ctx.warn("inlet_velocity", f"The inlet velocity is {speed:.3g} m/s; about 15 to 20 m/s is common.")
    turns = (body + cone / 2.0) / a
    out = {"diameter": d * 1000.0, "velocity": speed, "turns": turns}
    sizes = ("inlet_height", "inlet_width", "gas_outlet", "outlet_depth", "body_length", "cone_length", "dust_outlet")
    for key, share in zip(sizes, (a, b, outlet, depth, body, cone, dust), strict=True):
        out[key] = share * d * 1000.0
    if v["particle_density"] is not None:
        delta = v["particle_density"] - v["gas_density"]
        if delta <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the particles must be denser than the gas. No result is returned.",
                hint="Check whether the two densities were swapped.",
            )
        cut = math.sqrt(9.0 * v["gas_viscosity"] / 1000.0 * b * d / (2.0 * math.pi * turns * speed * delta))
        out["cut_diameter"] = cut * 1e6
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Standard cyclone dimensions (Stairmand, Swift, Lapple)",
        version="1.0.0",
        summary=(
            "All dimensions of a gas cyclone with standard proportions for a gas flow and an inlet velocity: "
            "body, inlet, gas outlet, cone and dust outlet. For six standard types, for several cyclones in "
            "parallel, with the cut size."
        ),
        keywords=(
            "cyclone dimensions",
            "Stairmand cyclone",
            "Swift cyclone",
            "Lapple standard cyclone",
            "high efficiency cyclone proportions",
            "cyclone sizing",
            "multicyclone",
            "旋风分离器尺寸",
            "标准旋风",
            "斯台尔曼",
            "旋风筒直径",
        ),
        inputs=(
            positive("gas_flow", "Total gas flow at the pressure and temperature in the cyclone.", "m**3/h", "Q"),
            Param(
                "cyclone_type",
                "Standard proportions: slim for high efficiency, general purpose, or wide for high throughput.",
                kind="choice",
                choices=(
                    "stairmand_high_efficiency",
                    "swift_high_efficiency",
                    "lapple_general",
                    "swift_general",
                    "stairmand_high_throughput",
                    "swift_high_throughput",
                ),
                required=False,
                default="lapple_general",
                default_reason="the general purpose standard",
            ),
            positive(
                "inlet_velocity",
                "Gas velocity in the inlet. Not used if the diameter is given.",
                "m/s",
                "v_g",
                required=False,
                default=18.0,
                default_reason="about 15 to 20 m/s is common",
            ),
            positive(
                "cyclones",
                "Cyclones in parallel.",
                "1",
                "z",
                whole=True,
                required=False,
                default=1,
                default_reason="single cyclone",
            ),
            positive(
                "body_diameter", "Diameter of the body, to check a cyclone you have.", "mm", "D_g", required=False
            ),
            positive(
                "particle_density", "Density of the particles, for the cut size.", "kg/m**3", "ρ_p", required=False
            ),
            positive(
                "gas_density",
                "Density of the gas.",
                "kg/m**3",
                "ρ_g",
                required=False,
                default=1.2,
                default_reason="air at 20 °C",
            ),
            positive(
                "gas_viscosity",
                "Dynamic viscosity of the gas.",
                "mPa*s",
                "μ",
                required=False,
                default=0.018,
                default_reason="air at 20 °C",
            ),
        ),
        outputs=(
            Output("diameter", "Inside diameter of the body.", "mm", "D"),
            Output("inlet_height", "Height of the inlet.", "mm", "a"),
            Output("inlet_width", "Width of the inlet.", "mm", "b"),
            Output("gas_outlet", "Diameter of the gas outlet pipe.", "mm", "D_e"),
            Output("outlet_depth", "Depth of the gas outlet pipe in the body.", "mm", "S"),
            Output("body_length", "Length of the cylindrical body.", "mm", "L_b"),
            Output("cone_length", "Length of the cone.", "mm", "L_c"),
            Output("dust_outlet", "Diameter of the dust outlet.", "mm", "D_d"),
            Output("velocity", "Gas velocity in the inlet.", "m/s", "v_i"),
            Output("turns", "Effective turns of the gas.", "1", "N_e"),
            Output("cut_diameter", "Particle size caught with 50 % efficiency.", "um", "d_50"),
        ),
        formulas=(
            "D = √[Q/(z·v_g·x_a·x_b)], or D = D_g",
            "a = x_a·D, b = x_b·D, D_e = x_e·D, S = x_S·D, L_b = x_L·D, L_c = x_c·D, D_d = x_d·D, x = proportions of the type",
            "v_i = Q/(z·a·b)",
            "N_e = (L_b + L_c/2)/a",
            "d_50 = √[9·μ·b/(2·π·N_e·v_i·(ρ_p − ρ_g))]",
        ),
        assumptions=(
            ("Tangential inlet; the gas is shared evenly between parallel cyclones."),
            ("The cut size follows the method of Lapple as in mechanical/S-6001."),
        ),
        limitations=(
            (
                "The method of Lapple was fitted to the Lapple proportions; for the other types the cut size is a "
                "rough guide."
            ),
            (
                "Several small cyclones catch finer dust than one large one, but need even distribution and a "
                "tight dust hopper."
            ),
            ("Check the pressure loss with mechanical/S-6002."),
        ),
        sources=(
            CYCLONE_RATIOS,
            CYCLONE_RATIOS_2,
            CYCLONE_SLIDES,
            CYCLONE_VELOCITY,
        ),
        related=(
            "mechanical/S-6001",
            "mechanical/S-6002",
        ),
        formula=_formula,
    )
)
