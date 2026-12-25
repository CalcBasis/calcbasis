"""mechanical/T-4207 — supporting legs of a floating roof (API 650, C.3.10 and H.4.2.2)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..steel.g2101_aisc_flexural_buckling import critical_stress
from ..steel.g2105_aisc_slender_element_column import AISC_E7
from ._common import GRAVITY, OTHER_EDITIONS, api650, positive

CALC_ID = "mechanical/T-4207"
EXTERNAL_LIVE = 1.2  # kPa, C.3.10.2
INTERNAL_LIVE = {"no": 0.6, "yes": 0.24}  # kPa, H.4.2.2.2
TWO_MEN = 2.2  # kN
SAFETY = 1.67


def _formula(v, ctx):
    od, wall = v["outer_diameter"], v["wall_thickness"]
    if 2.0 * wall >= od:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the wall is thicker than the radius of the leg.",
            hint="Give the outer diameter and the wall of the pipe.",
        )
    if od / wall > 0.11 * v["elastic_modulus"] / v["yield_strength"]:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the wall is so thin that it buckles by itself.",
            hint="Appendix C asks for Schedule 80 legs. For slender walls use mechanical/G-2105.",
        )
    area = math.pi / 4.0 * v["roof_diameter"] ** 2
    dead = v["roof_mass"] * GRAVITY / 1000.0
    if v["roof_type"] == "external":
        live, point = EXTERNAL_LIVE, 0.0
    else:
        live, point = max(INTERNAL_LIVE[v["automatic_drains"]], v["external_pressure"]), TWO_MEN
    share = v["uneven_factor"] / v["legs"]
    load = dead * share + max(live * area * share, point)
    inner = od - 2.0 * wall
    metal = math.pi / 4.0 * (od**2 - inner**2)
    slender = v["length_factor"] * v["leg_length"] * 1000.0 / (math.sqrt(od**2 + inner**2) / 4.0)
    if slender > 200.0:
        ctx.warn("slender_leg", "The slenderness is above 200, the preferred limit of AISC 360.")
    _, stress, _ = critical_stress(v["yield_strength"], v["elastic_modulus"], slender)
    capacity = stress * metal / SAFETY / 1000.0
    use = 100.0 * load / capacity
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("leg_overloaded", "The leg can buckle under its load.")
    return {
        "leg_load": load,
        "leg_capacity": capacity,
        "utilization": use,
        "live_load": live,
        "dead_load": dead,
        "slenderness": slender,
        "critical_stress": stress,
    }


register(
    Calculation(
        id=CALC_ID,
        name="API 650 floating roof support legs",
        version="1.1.0",
        summary="Load on the pipe legs of a floating roof that rests on the tank bottom, with the live loads of API 650, Appendix C or H, and the buckling strength of the leg by AISC 360.",
        keywords=(
            "floating roof legs",
            "floating roof support leg load",
            "API 650 C.3.10 legs",
            "internal floating roof leg buckling",
            "浮顶支柱",
            "浮盘支腿强度",
            "浮顶立柱载荷",
        ),
        inputs=(
            Param(
                "roof_type",
                "Roof in an open tank (external, Appendix C) or under a fixed roof (internal, Appendix H).",
                kind="choice",
                choices=("external", "internal"),
                default="external",
                default_reason="the heavier live load",
            ),
            positive("roof_diameter", "Outside diameter of the floating roof.", "m", "D_r"),
            positive("roof_mass", "Mass of the whole floating roof with seal and all parts on it.", "kg", "m_r"),
            positive("legs", "Number of legs that carry the roof.", None, "n", whole=True, hard_max=2000.0),
            Param(
                "uneven_factor",
                "Load of the worst leg over the mean load.",
                unit="1",
                symbol="k_u",
                default=1.0,
                default_reason="legs share the load equally",
                hard_min=1.0,
                hard_max=10.0,
            ),
            Param(
                "automatic_drains",
                "Internal roof with drains that open by themselves.",
                kind="choice",
                choices=("yes", "no"),
                default="no",
                default_reason="the heavier live load of 0.6 kPa",
            ),
            Param(
                "external_pressure",
                "Design external pressure of an internal floating roof.",
                unit="kPa",
                symbol="P_fe",
                default=0.24,
                default_reason="the smallest value of H.4.2.2.2",
                hard_min=0.24,
                hard_max=10.0,
            ),
            positive("outer_diameter", "Outer diameter of the leg.", "mm", "d_o"),
            positive("wall_thickness", "Wall thickness of the leg, less corrosion.", "mm", "t"),
            positive("leg_length", "Free length from the pad to the roof in the high position.", "m", "L"),
            Param(
                "length_factor",
                "Effective length factor for buckling.",
                unit="1",
                symbol="K",
                default=1.0,
                default_reason="held sideways at both ends",
                hard_min=0.5,
                hard_max=2.5,
            ),
            positive("yield_strength", "Minimum yield strength of the leg.", "MPa", "F_y"),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="29,000 ksi, the value AISC 360 states for steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("leg_load", "Load on the worst leg.", "kN", "P"),
            Output("leg_capacity", "Allowable load of a leg.", "kN", "P_a"),
            Output("utilization", "Load over allowable load.", "percent", "η"),
            Output("live_load", "Uniform load on the roof beside its weight.", "kPa", "q"),
            Output("dead_load", "Weight of the roof.", "kN", "W_r"),
            Output("slenderness", "Slenderness of the leg.", "1", "λ"),
            Output("critical_stress", "Buckling stress of the leg.", "MPa", "F_cr"),
        ),
        formulas=(
            "External roof: q = 1.2 kPa, P_2 = 0; internal roof: q = max(P_fe, 0.6 kPa or 0.24 kPa with automatic drains), P_2 = 2.2 kN",
            "W_r = m_r·g, P = k_u·W_r/n + max(k_u·q·π/4·D_r²/n, P_2)",
            "λ = K·L/r, r = √(d_o² + d_i²)/4, d_i = d_o − 2·t",
            "F_e = π²·E/λ²; F_cr = 0.658^(F_y/F_e)·F_y for F_y/F_e ≤ 2.25, otherwise 0.877·F_e",
            "P_a = F_cr·π/4·(d_o² − d_i²)/1.67, η = P/P_a",
        ),
        assumptions=(
            "The two men on an internal roof (2.2 kN) stand right above one leg.",
            "The load comes straight down on the leg. The roof is held sideways by the seal and the shell.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "An uneven tank bottom loads some legs more. Use uneven_factor, or measure the bottom.",
            "The joint of leg and deck, the sleeve, the pin and the landing pad on the bottom need their own check.",
            "Rainwater or product left on the roof is not included.",
        ),
        sources=(
            api650("C.3.10.2 and H.4.2.2", "Live loads on the legs of external and internal floating roofs."),
            AISC_E7,
        ),
        related=("mechanical/T-4201", "mechanical/T-4210", "mechanical/G-2101", "mechanical/G-2105"),
        formula=_formula,
    )
)
