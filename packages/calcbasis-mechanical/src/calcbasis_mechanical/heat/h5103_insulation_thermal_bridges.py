"""mechanical/H-5103 — support rings and pins through insulation."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import own, positive, scope_error, temperature
from ._insulation import AMBIENT, CONDUCTIVITY, SURFACE, THICKNESS

CALC_ID = "mechanical/H-5103"


BRIDGES = own(
    "Bounds of the heat flow through insulation with metal parts",
    "Derived from Fourier's law with separate parallel paths and with a surface of one temperature; the true value "
    "lies between the two.",
)


def _path(v, given, names):
    """Share of the area and conductivity of one kind of bridge."""
    if all(x is None for x in given):
        return 0.0, 0.0
    if any(x is None for x in given):
        raise CalcError("missing_input", f"{CALC_ID}: {names} belong together.", hint="Give all three or none.")
    return given[0], given[2]


def _formula(v, ctx):
    pins = _path(v, (v["pin_density"], v["pin_diameter"], v["pin_conductivity"]), "the three inputs of the pins")
    strips = _path(v, (v["strip_length"], v["strip_thickness"], v["strip_conductivity"]), "the three inputs of rings")
    pin_share = pins[0] * math.pi * ((v["pin_diameter"] or 0.0) / 2000.0) ** 2
    strip_share = strips[0] * (v["strip_thickness"] or 0.0) / 1000.0
    share = pin_share + strip_share
    if share == 0.0:
        raise CalcError("missing_input", f"{CALC_ID}: no bridge is given.", hint="Give pins or rings.")
    if share > 0.2:
        raise scope_error(CALC_ID, "the bridges take more than 20 % of the area.", "Check their size and number.")
    s, k, film = v["insulation_thickness"] / 1000.0, v["conductivity"], 1.0 / v["coefficient"]
    drop = v["wall_temperature"] - v["ambient_temperature"]
    if drop == 0.0:
        raise scope_error(CALC_ID, "wall and air have the same temperature.", "Check the temperatures.")
    clean = 1.0 / (s / k + film)
    low, mixed = (1.0 - share) * clean, (1.0 - share) * k
    out = {}
    for part, conductivity, name in (
        (pin_share, pins[1], "pin_surface_temperature"),
        (strip_share, strips[1], "strip_surface_temperature"),
    ):
        if part:
            along = s / conductivity
            low += part / (along + film)
            mixed += part * conductivity
            out[name] = v["wall_temperature"] - drop * along / (along + film)
    high = 1.0 / (s / mixed + film)
    if high / clean > 1.3:
        ctx.warn("large_bridge", "The bridges may add more than 30 %: use stainless steel, fewer or interrupted parts.")
    return {
        "added_low": low / clean - 1.0,
        "added_high": high / clean - 1.0,
        "heat_flux_clean": drop * clean,
        "heat_flux_low": drop * low,
        "heat_flux_high": drop * high,
        "effective_conductivity": mixed,
        "metal_share": share,
        **out,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Support rings, rails and pins through insulation: added heat loss",
        version="1.0.0",
        summary=(
            "How much the pins, rings, rails and spacers that carry the insulation and its cladding add to the "
            "heat loss, between two bounds, with the temperature where they reach the surface."
        ),
        keywords=(
            "support ring thermal bridge insulation",
            "support ring heat loss",
            "cladding support heat loss",
            "insulation spacer rail bridge",
            "rings and pins through insulation",
            "保温支承圈热桥",
            "支承圈散热",
            "支撑圈附加热损失",
            "保温龙骨热桥",
            "保温层金属支撑",
        ),
        inputs=(
            THICKNESS,
            CONDUCTIVITY,
            SURFACE,
            temperature("wall_temperature", "Temperature of the wall.", "t_w"),
            AMBIENT,
            positive("pin_density", "Pins per area.", "1/m**2", "n", required=False),
            positive("pin_diameter", "Diameter of a pin.", "mm", "d", required=False),
            positive("pin_conductivity", "Thermal conductivity of the pins.", "W/(m*K)", "k_p", required=False),
            positive("strip_length", "Length of rings, rails or spacers per area.", "1/m", "l", required=False),
            positive(
                "strip_thickness",
                "Thickness of the ring or rail across its length; for spacers their mean metal thickness.",
                "mm",
                "b",
                required=False,
            ),
            positive(
                "strip_conductivity", "Thermal conductivity of the rings or rails.", "W/(m*K)", "k_b", required=False
            ),
        ),
        outputs=(
            Output("added_low", "Added heat loss, lower bound.", "1", "x_1"),
            Output("added_high", "Added heat loss, upper bound.", "1", "x_2"),
            Output("heat_flux_clean", "Heat flux without the bridges.", "W/m**2", "q_0"),
            Output("heat_flux_low", "Heat flux, lower bound.", "W/m**2", "q_1"),
            Output("heat_flux_high", "Heat flux, upper bound.", "W/m**2", "q_2"),
            Output(
                "effective_conductivity",
                "Conductivity of insulation and bridges together, upper bound.",
                "W/(m*K)",
                "k_e",
            ),
            Output("metal_share", "Share of the area taken by the bridges.", "1", "φ"),
            Output("pin_surface_temperature", "Highest temperature where a pin reaches the surface.", "degC", "t_p"),
            Output("strip_surface_temperature", "Highest temperature where a ring reaches the surface.", "degC", "t_b"),
        ),
        formulas=(
            "φ_p = n·π·d²/4, φ_b = l·b, φ = φ_p + φ_b",
            "q_0 = (t_w − t_a)/(s/k + 1/h)",
            "q_1 = (t_w − t_a)·((1 − φ)/(s/k + 1/h) + φ_p/(s/k_p + 1/h) + φ_b/(s/k_b + 1/h))",
            "k_e = (1 − φ)·k + φ_p·k_p + φ_b·k_b, q_2 = (t_w − t_a)/(s/k_e + 1/h)",
            "x_1 = q_1/q_0 − 1, x_2 = q_2/q_0 − 1",
            "t_p = t_w − (t_w − t_a)·(s/k_p)/(s/k_p + 1/h), t_b likewise with k_b",
        ),
        assumptions=(
            "Bridges go through the whole insulation from the wall to its surface.",
            (
                "Lower bound: no heat moves sideways. Upper bound: insulation surface and cladding have one "
                "temperature, as under a sheet of metal."
            ),
        ),
        limitations=(
            (
                "Pins that end inside the insulation or under a cap of insulation add less than the lower bound of a "
                "full pin."
            ),
            "Supports of a vessel or pipe are not covered: use the conductance in mechanical/H-5101.",
        ),
        sources=(BRIDGES,),
        related=(
            "mechanical/H-1007",
            "mechanical/H-5101",
            "mechanical/H-5102",
            "mechanical/H-1005",
        ),
        formula=_formula,
    )
)
