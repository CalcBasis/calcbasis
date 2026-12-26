"""mechanical/H-5012 — heat loss and surface temperature to GB 50264."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import positive
from ._gb50264 import (
    AIR,
    FLUX_LIMIT,
    MEDIUM,
    OUTER_LIMIT,
    SURFACE,
    bare_diameter,
    check_interface,
    difference,
    gb50264,
    missing,
    resistance,
    warn_hot_surface,
)

CALC_ID = "mechanical/H-5012"


LOSSES = gb50264(
    "Clauses 5.4.3, 5.5 and 5.6",
    "Read for the losses of one and two layers on cylinders and flat walls, the whole loss of a sphere, the temperature "
    "of the surface and the temperature between the layers.",
)


def _formula(v, ctx):
    apart = difference(CALC_ID, v)
    if (v["outer_thickness"] is None) != (v["outer_conductivity"] is None):
        raise missing(CALC_ID, "an outer layer needs thickness and conductivity.", "Give both or none.")
    layers = [(v["thickness"], v["conductivity"])]
    if v["outer_thickness"] is not None:
        layers.append((v["outer_thickness"], v["outer_conductivity"]))
    inner, surface = bare_diameter(CALC_ID, v), v["surface_coefficient"]
    if v["body"] == "sphere":
        diameters = [inner]
        for d, _ in layers:
            diameters.append(diameters[-1] + 2.0 * d / 1000.0)
        outer = diameters[-1]
        parts = [
            outer**2 / (2.0 * k) * (b - a) / (a * b)
            for a, b, (_, k) in zip(diameters[:-1], diameters[1:], layers, strict=True)
        ] + [1.0 / surface]
    else:
        parts, outer = resistance(inner, [(d / 1000.0, k) for d, k in layers], surface)
    flux = apart / sum(parts)
    skin = v["ambient_temperature"] + flux / surface
    out = {"heat_flux": flux, "surface_temperature": skin}
    if inner is not None:
        out["outer_diameter"] = outer * 1000.0
    if v["body"] == "pipe":
        out["line_loss"] = math.pi * outer * flux
        if v["length"] is not None:
            out["total_loss"] = out["line_loss"] * v["length"] / 1000.0
    elif v["body"] == "sphere":
        out["total_loss"] = math.pi * outer**2 * flux / 1000.0
    elif v["area"] is not None:
        out["total_loss"] = flux * v["area"] / 1000.0
    between = skin
    if len(layers) == 2:
        between = v["medium_temperature"] - flux * parts[0]
        out["interface_temperature"] = between
        out["mean_outer"] = (between + skin) / 2.0
        check_interface(CALC_ID, ctx, v, between)
    out["mean_inner"] = (v["medium_temperature"] + between) / 2.0
    if apart > 0.0:
        warn_hot_surface(ctx, skin, v["ambient_temperature"])
    if v["flux_limit"] is not None and abs(flux) > v["flux_limit"] * (1.0 + 1e-9):
        ctx.warn("above_limit", "The loss is above flux_limit.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat or cold loss and surface temperature of insulation (GB 50264)",
        version="1.0.0",
        summary=(
            "Heat or cold loss per area and per length, surface temperature and temperature between the layers of "
            "one or two layers of insulation on a pipe, a flat wall or a sphere after GB 50264-2013, and the loss "
            "of the whole length or area."
        ),
        keywords=(
            "GB 50264 heat loss insulated pipe",
            "surface temperature of insulation Chinese code",
            "heat loss double layer insulation",
            "绝热层热损失量",
            "冷损失量计算",
            "绝热层外表面温度",
            "双层绝热 界面温度",
            "保温管道散热损失",
            "GB 50264 5.4.3",
            "每米管道热损失",
        ),
        inputs=(
            Param(
                "body",
                "pipe: pipes and round equipment; flat: flat walls and ducts; sphere: spherical vessels.",
                kind="choice",
                choices=("pipe", "flat", "sphere"),
            ),
            positive(
                "pipe_diameter",
                "Outer diameter of the pipe or sphere under the insulation.",
                "mm",
                "D_0",
                required=False,
            ),
            MEDIUM,
            AIR,
            positive("thickness", "Thickness of the insulation, or of its inner layer.", "mm", "δ_1"),
            positive("conductivity", "Thermal conductivity of this layer at its mean temperature.", "W/(m*K)", "λ_1"),
            positive("outer_thickness", "Thickness of an outer layer.", "mm", "δ_2", required=False),
            positive(
                "outer_conductivity",
                "Thermal conductivity of the outer layer at its mean temperature.",
                "W/(m*K)",
                "λ_2",
                required=False,
            ),
            SURFACE,
            OUTER_LIMIT,
            positive("length", "Length of the pipe.", "m", "L", required=False),
            positive("area", "Area of a flat wall.", "m**2", "A", required=False),
            FLUX_LIMIT,
        ),
        outputs=(
            Output("outer_diameter", "Outer diameter of the insulation.", "mm", "D_2"),
            Output("heat_flux", "Heat flow per outer area; negative when heat flows in.", "W/m**2", "Q"),
            Output("line_loss", "Heat flow per length of pipe.", "W/m", "q"),
            Output("surface_temperature", "Temperature of the outer surface.", "degC", "T_s"),
            Output("interface_temperature", "Temperature between the layers.", "degC", "T_1"),
            Output("total_loss", "Heat flow of the length, the area or the whole sphere.", "kW", "Q_1"),
            Output("mean_inner", "Mean temperature of the inner or only layer, for its conductivity.", "degC", "T_m1"),
            Output("mean_outer", "Mean temperature of the outer layer.", "degC", "T_m2"),
        ),
        formulas=(
            "pipe: Q = (T_0 − T_a)/[D_2/(2·λ_1)·ln(D_1/D_0) + D_2/(2·λ_2)·ln(D_2/D_1) + 1/α_s], q = π·D_2·Q",
            "flat: Q = (T_0 − T_a)/(δ_1/λ_1 + δ_2/λ_2 + 1/α_s)",
            "sphere: Q = (T_0 − T_a)/[D_2²/(2·λ_1)·(1/D_0 − 1/D_1) + D_2²/(2·λ_2)·(1/D_1 − 1/D_2) + 1/α_s]",
            "T_s = T_a + Q/α_s",
            "T_1 = T_0 − Q·R_1, R_1 the first term of the sum",
            "Q_1 = q·L (pipe), Q·A (flat), π·D_2²·α_s·(T_s − T_a) (sphere)",
            "T_m1 = (T_0 + T_1)/2, T_m2 = (T_1 + T_s)/2; one layer: D_2 = D_1, T_1 = T_s",
        ),
        assumptions=(
            "Steady heat flow; the conductivity is that at the mean temperature of the insulation.",
            "The surface coefficient is the same all round and does not change with the thickness.",
            "The layers touch without a resistance between them.",
            ("The code gives one layer on spheres; the second follows from the same conduction through a round shell."),
        ),
        limitations=(
            "Compare the loss with annex B of the code for hot and mechanical/H-5011 for cold insulation.",
            (
                "The conductivities belong to the mean temperatures in the results: repeat with new values if they "
                "differ."
            ),
            "Supports, valves and flanges come on top: see mechanical/H-5101 and H-5103.",
            ("GB/T 4272-2024 and GB/T 8175-2025 are newer than this code and were not read: check their limits too."),
        ),
        sources=(LOSSES,),
        related=(
            "mechanical/P-802",
            "mechanical/H-5003",
            "mechanical/H-5004",
            "mechanical/H-5011",
            "mechanical/H-5013",
        ),
        formula=_formula,
    )
)
