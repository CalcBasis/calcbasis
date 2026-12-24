"""mechanical/R-1009 — Strength of confined concrete (EN 1992-1-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._abroad import (
    ALPHA_CC,
    CYLINDER,
    SCOPE_EN,
    check_range,
    en1992,
    en_strains,
)
from ._beam import (
    statics,
)

CALC_ID = "mechanical/R-1009"


def _formula(v, ctx):
    f = v["concrete_strength"]
    check_range("en1992", f, None, CALC_ID)
    hoop = [v[name] for name in ("core_diameter", "hoop_diameter", "hoop_spacing", "hoop_stress")]
    side = v["lateral_stress"]
    if side is None:
        if any(value is None for value in hoop):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: give lateral_stress, or the four values of round hoops.",
                hint="Round hoops need core_diameter, hoop_diameter, hoop_spacing and hoop_stress.",
            )
        core, bar, space, stress = hoop
        side = 2.0 * stress * math.pi * bar * bar / 4.0 / (core * space)
        if space >= core:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: hoops this far apart do not hold the concrete.",
                hint="The spacing must be well below the diameter of the core.",
            )
        if v["arching"] == "hoops":
            side *= (1.0 - space / (2.0 * core)) ** 2
        elif v["arching"] == "spiral":
            side *= 1.0 - space / (2.0 * core)
    elif any(value is not None for value in hoop):
        raise CalcError(
            "invalid_value", f"{CALC_ID}: give lateral_stress or the hoops, not both.", hint="Leave one of them out."
        )
    raised = f + 5.0 * side if side <= 0.05 * f else 1.125 * f + 2.5 * side
    strains = en_strains(f)
    return {
        "confined_strength": raised,
        "confined_design_strength": v["long_term_factor"] * raised / 1.5,
        "strength_gain": 100.0 * (raised / f - 1.0),
        "peak_strain": 1000.0 * strains.parabola * (raised / f) ** 2,
        "end_strain": 1000.0 * strains.ultimate + 200.0 * side / f,
        "lateral_stress_used": side,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Strength of confined concrete (EN 1992-1-1)",
        version="1.0.0",
        summary="Higher strength and larger strains of concrete that links or hoops hold together, to EN 1992-1-1, 3.1.9.",
        keywords=(
            "confined concrete",
            "confinement",
            "lateral pressure",
            "hoops",
            "spiral",
            "ultimate strain",
            "ductility",
            "EN 1992",
            "Eurocode 2",
            "约束混凝土",
            "侧向压应力",
            "螺旋箍筋",
            "极限压应变",
        ),
        inputs=(
            CYLINDER,
            not_negative(
                "lateral_stress",
                "Effective lateral pressure on the concrete, the same in both directions.",
                "MPa",
                "σ_2",
                False,
            ),
            positive(
                "core_diameter",
                "Diameter of the core of a round column, from centre to centre of the hoop.",
                "mm",
                "D_c",
                False,
            ),
            positive("hoop_diameter", "Diameter of the bar of the hoop or spiral.", "mm", "φ", False),
            positive("hoop_spacing", "Distance between hoops, or pitch of the spiral.", "mm", "s", False),
            positive(
                "hoop_stress", "Stress in the hoops at failure, at most the design yield strength.", "MPa", "σ_s", False
            ),
            Param(
                "arching",
                "How to count the soft concrete between round hoops: hoops, spiral or full pressure.",
                kind="choice",
                choices=("hoops", "spiral", "full"),
                default="hoops",
                default_reason="the smallest pressure of the three",
            ),
            ALPHA_CC,
        ),
        outputs=(
            Output("confined_strength", "Characteristic strength of the confined concrete.", "MPa", "f_ckc"),
            Output("confined_design_strength", "Design strength of the confined concrete.", "MPa", "f_cdc"),
            Output("strength_gain", "Gain of strength.", "percent", "Δf"),
            Output("peak_strain", "Strain where the full strength is reached.", "mm/m", "ε_c2c"),
            Output("end_strain", "Largest strain.", "mm/m", "ε_cu2c"),
            Output("lateral_stress_used", "Lateral pressure that was counted.", "MPa", "σ_2"),
        ),
        formulas=(
            "σ_2 ≤ 0.05·f_ck: f_ckc = f_ck·(1 + 5·σ_2/f_ck)",
            "σ_2 > 0.05·f_ck: f_ckc = f_ck·(1.125 + 2.5·σ_2/f_ck)",
            "f_cdc = α_cc·f_ckc/1.5",
            "ε_c2c = ε_c2·(f_ckc/f_ck)²",
            "ε_cu2c = ε_cu2 + 0.2·σ_2/f_ck",
            "round hoops: σ_2 = k_e·2·σ_s·(π·φ²/4)/(D_c·s)",
            "k_e = (1 − s/(2·D_c))² for hoops, 1 − s/(2·D_c) for a spiral, 1 for full pressure",
        ),
        assumptions=(
            "The pressure of round hoops follows from the balance of the hoop pull over half a hoop.",
            "Between the hoops the concrete arches at 45°, so the smallest held core has the diameter D_c − s/2.",
        ),
        limitations=(
            SCOPE_EN,
            "For the same pressure in both directions. In a square column the pressure acts only near the corners and ties, so work out the effective value first.",
            "Only the core inside the hoops is confined. The cover breaks off.",
        ),
        sources=(
            en1992("3.1.9", "Confined concrete, Expressions (3.24) to (3.27)."),
            statics,
        ),
        related=(
            "mechanical/R-1008",
            "mechanical/R-4506",
            "mechanical/R-4508",
        ),
        formula=_formula,
    )
)
