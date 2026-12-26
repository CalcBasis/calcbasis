"""mechanical/Z-5201 — pull, strength and power of a modular plastic belt."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import MODULAR_COLDEST, MODULAR_PULL, MODULAR_TEMPERATURE, G, interpolate, scope_error

CALC_ID = "mechanical/Z-5201"


def _formula(v, ctx):
    material, warmth = v["material"], v["temperature"]
    table = MODULAR_TEMPERATURE[material]
    if warmth > table[-1][0] or warmth < MODULAR_COLDEST[material]:
        raise scope_error(
            CALC_ID,
            f"the guide gives no strength for {material} at {warmth:g} °C.",
            f"Its range is {MODULAR_COLDEST[material]:g} to {table[-1][0]:g} °C.",
        )
    left = interpolate(table, max(warmth, table[0][0]))
    load = v["product_load"] * v["length"]
    belt = 2.0 * v["belt_mass"] * v["belt_width"] / 1000.0 * v["length"]
    slope = math.sin(math.radians(v["slope"]))
    pull = G * (v["rail_friction"] * (load + belt) + v["product_friction"] * load + load * slope)
    service = 1.0 + 0.2 * (v["starts_loaded"] == "yes") + 0.2 * (v["tail_drive"] == "yes")
    service += 0.2 * (v["speed"] > 30.0) + 0.4 * (v["slope"] != 0.0)
    out = {"effective_pull": pull, "service_factor": service, "temperature_factor": left}
    out["power"] = pull * v["speed"] / 60000.0
    if material == "PP" and warmth < 7.0:
        ctx.warn("brittle", "Below 7 °C this material must be kept from impact and started smoothly.")
    if pull <= 0.0:
        ctx.warn(
            "load_drives", "The load drives the belt: the drive must brake, and this strength check does not apply."
        )
        return out
    design = pull * service / left
    share = design / v["belt_width"] / v["allowed_pull"]
    out["design_pull"] = design
    out["pull_per_width"] = design / v["belt_width"]
    out["utilization"] = share
    out["shaft_load"] = pull * service + v["sprocket_mass"] * G
    for limit, spacing in ((0.2, 160.0), (0.4, 100.0), (0.6, 80.0), (0.8, 60.0)):
        if share <= limit * (1.0 + 1e-9):
            out["sprocket_spacing"] = spacing
            break
    else:
        if share > 1.0 + 1e-9:
            ctx.warn("belt_too_weak", "The design pull is above the strength of the belt.")
        else:
            ctx.warn("ask_maker", "Above 80 % of the strength the guide gives no sprocket spacing: ask the belt maker.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pull, strength and power of a modular plastic belt",
        version="1.0.0",
        summary="Effective pull of a straight modular plastic belt with friction, accumulated products and slope, corrected for service and temperature, against the strength of the belt; sprocket spacing, shaft load and power.",
        keywords=(
            "modular belt",
            "plastic modular belt",
            "belt pull",
            "accumulated products",
            "sprocket spacing",
            "temperature factor",
            "模块带",
            "塑料链板",
            "链板带",
            "积放",
            "链轮间距",
        ),
        inputs=(
            Param("length", "Length of the conveyor.", unit="m", symbol="l", hard_min=0.0, hard_min_exclusive=True),
            Param("belt_width", "Width of the belt.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "belt_mass",
                "Mass of the belt per area.",
                unit="kg/m**2",
                symbol="w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("product_load", "Products per length of conveyor.", unit="kg/m", symbol="q", hard_min=0.0),
            Param(
                "rail_friction",
                "Friction factor between belt and wear strips.",
                symbol="μ_T",
                hard_min=0.0,
                hard_max=2.0,
            ),
            Param(
                "product_friction",
                "Friction factor between belt and stopped products.",
                symbol="μ_ST",
                required=False,
                default=0.0,
                default_reason="no accumulation",
                hard_min=0.0,
                hard_max=2.0,
            ),
            Param(
                "slope",
                "Slope, positive uphill.",
                unit="deg",
                symbol="α",
                required=False,
                default=0.0,
                default_reason="level conveyor",
                hard_min=-60.0,
                hard_max=60.0,
            ),
            Param("speed", "Belt speed.", unit="m/min", symbol="v", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "starts_loaded",
                "Starts and stops often with load on the belt.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="the usual case",
            ),
            Param(
                "tail_drive",
                "The drive pushes from the tail.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="the usual case",
            ),
            Param("material", "Material of the belt.", kind="choice", choices=("PE", "PP", "POM", "PA", "PA_HT")),
            Param(
                "temperature",
                "Temperature of the belt.",
                unit="degC",
                symbol="T",
                required=False,
                default=20.0,
                default_reason="room temperature",
                hard_min=-273.15,
            ),
            Param(
                "allowed_pull",
                "Strength of the belt per width at 20 °C, from its data sheet.",
                unit="N/mm",
                symbol="C_3max",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "sprocket_mass",
                "Mass of the shaft with its sprockets.",
                unit="kg",
                symbol="m_W",
                required=False,
                default=0.0,
                default_reason="left out of the shaft load",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("effective_pull", "Effective pull; negative if the load drives the belt.", "N", "F_U"),
            Output("service_factor", "Operational factor.", "1", "C_1"),
            Output("temperature_factor", "Strength left at this temperature.", "1", "C_2"),
            Output("design_pull", "Pull for the choice of the belt.", "N", "F_B"),
            Output("pull_per_width", "Design pull per width.", "N/mm", "C_3"),
            Output("utilization", "Design pull over strength.", "1", "u"),
            Output(
                "sprocket_spacing",
                "Greatest guide value for the distance of the sprockets on the drive shaft.",
                "mm",
                "e_s",
            ),
            Output("shaft_load", "Load on the drive shaft.", "N", "F_W"),
            Output("power", "Power at the drive shaft; negative if it must brake.", "kW", "P_A"),
        ),
        formulas=(
            "m = q·l, m_B = 2·w·b·l",
            "F_U = μ_T·g·(m + m_B) + μ_ST·g·m + g·m·sin α",
            "F_B = F_U·C_1/C_2, C_3 = F_B/b ≤ C_3max",
            "F_W = F_U·C_1 + m_W·g, P_A = F_U·v/60000",
        ),
        assumptions=(
            "Carrying and return strand are each as long as the conveyor; the turns are left out.",
            "Stopped products lie on the whole length if a friction factor for them is given.",
            "Between the temperatures of the table the strength changes evenly.",
        ),
        limitations=(
            "Friction factors depend strongly on dirt and wear. Take them from the belt maker for your materials.",
            "Conveyors with a bend up or down need more pull than this at the hold down shoes.",
            "The temperature factors are those of one maker.",
        ),
        sources=(MODULAR_PULL,),
        related=(
            "mechanical/Z-5203",
            "mechanical/Z-5204",
            "mechanical/Z-5205",
            "mechanical/Z-5207",
        ),
        formula=_formula,
    )
)
