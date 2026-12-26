"""mechanical/Z-2106 — resistance and load of a conveyor pulley."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BELT_WIDTH, PULLEY_LOAD, G, belt_code

CALC_ID = "mechanical/Z-2106"


def _formula(v, ctx):
    if v["shaft_diameter"] >= v["pulley_diameter"]:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the shaft must be thinner than the pulley.", hint="Check both diameters."
        )
    one, two = v["tension_in"], v["tension_out"]
    width = v["belt_width"] / 1000.0
    mean = 500.0 * (one + two)
    lead, stiff = (9.0, 140.0) if v["carcass"] == "fabric" else (12.0, 200.0)
    wrap = lead * (stiff * width + 0.01 * mean) * v["belt_thickness"] / v["pulley_diameter"]
    pull = math.sqrt(max(0.0, one**2 + two**2 - 2.0 * one * two * math.cos(math.radians(v["wrap_angle"]))))
    weight = v["pulley_mass"] * G / 1000.0
    up = math.sin(math.radians(v["pull_elevation"]))
    load = math.sqrt(max(0.0, pull**2 + weight**2 - 2.0 * pull * weight * up))
    bearing = 5.0 * v["shaft_diameter"] / v["pulley_diameter"] * load
    if v["belt_thickness"] / v["pulley_diameter"] > 0.04:
        ctx.warn("small_pulley", "The belt is thick for this pulley; check the least diameter of its maker.")
    return {
        "shaft_load": load,
        "belt_pull": pull,
        "wrap_resistance": wrap,
        "bearing_resistance": bearing,
        "total_resistance": wrap + bearing,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Resistance and load of a conveyor pulley",
        version="1.0.0",
        summary="Force to bend a fabric or steel cord belt around a pulley, friction of its bearings, and the load on the shaft from both belt tensions and the weight.",
        keywords=(
            "pulley resistance",
            "wrap resistance",
            "pulley bearing friction",
            "resultant pulley load",
            "belt bending resistance",
            "滚筒阻力",
            "缠绕阻力",
            "滚筒轴承阻力",
            "滚筒合力",
            "改向滚筒",
        ),
        inputs=(
            BELT_WIDTH,
            Param("carcass", "Fabric or steel cord belt.", kind="choice", choices=("fabric", "steel_cord")),
            Param(
                "belt_thickness", "Thickness of the belt.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "pulley_diameter",
                "Diameter of the pulley.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shaft_diameter",
                "Diameter of the shaft in the bearings.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("tension_in", "Belt tension on one side, whole width.", unit="kN", symbol="T_1", hard_min=0.0),
            Param("tension_out", "Belt tension on the other side.", unit="kN", symbol="T_2", hard_min=0.0),
            Param(
                "wrap_angle",
                "Angle of contact.",
                unit="deg",
                symbol="φ",
                required=False,
                default=180.0,
                default_reason="belt turns back",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=360.0,
            ),
            Param(
                "pulley_mass",
                "Mass of the turning pulley.",
                unit="kg",
                symbol="m_t",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "pull_elevation",
                "Angle of the resulting belt pull above the level: 90 deg up, -90 deg down.",
                unit="deg",
                symbol="ε",
                required=False,
                default=0.0,
                default_reason="belt leaves level",
                hard_min=-90.0,
                hard_max=90.0,
            ),
        ),
        outputs=(
            Output("shaft_load", "Load on the shaft with the weight.", "kN", "R_v"),
            Output("belt_pull", "Resulting pull of both belt runs.", "kN", "F_T"),
            Output("wrap_resistance", "Resistance of the belt at the pulley.", "N", "R_w"),
            Output("bearing_resistance", "Resistance of the bearings, at the belt.", "N", "R_b"),
            Output("total_resistance", "Sum of both.", "N", "R_wb"),
        ),
        formulas=(
            "T_av = (T_1 + T_2)/2",
            "R_w = 9·B·(140 + 0.01·T_av/B)·t/D (fabric)",
            "R_w = 12·B·(200 + 0.01·T_av/B)·t/D (steel cord)",
            "F_T² = T_1² + T_2² − 2·T_1·T_2·cos φ",
            "R_v² = F_T² + (m_t·g)² − 2·F_T·m_t·g·sin ε, R_b = 0.005·(d/D)·R_v",
        ),
        assumptions=(
            "Lengths in m and forces in N in the formula of the wrap resistance; the constants belong to these units.",
            "The pulley turns on roller bearings.",
        ),
        limitations=(
            "For the drive pulley the two resistances do not add to the belt pull but to the power: see mechanical/Z-2201.",
            "The warning at a belt thicker than 1/25 of the pulley is a rough screen of this page, not a rule of the code.",
        ),
        sources=(
            belt_code("Clause 8.5.1.3, equations 14 to 16", "Read for both resistances."),
            PULLEY_LOAD,
        ),
        related=(
            "mechanical/Z-2101",
            "mechanical/Z-2201",
            "mechanical/Z-3001",
            "mechanical/M-2006",
            "mechanical/M-3101",
        ),
        formula=_formula,
    )
)
