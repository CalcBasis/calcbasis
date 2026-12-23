"""mechanical/C-2509 — Sliding of a footing in an earthquake (Eurocode 8)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._bearing import en1998
from ._gb import positive, zero

CALC_ID = "mechanical/C-2509"
SCOPE = "Follows EN 1998-5:2004 with its recommended values. The National Annex may set others."


def _formula(v, ctx):
    push, drained = v["shear"], v["base"] == "above_water"
    if drained:
        if v["vertical_load"] is None or v["interface_angle"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a base above the water table needs vertical_load and interface_angle.",
                hint="Use the smallest vertical load of the seismic situation.",
            )
        friction = v["vertical_load"] * math.tan(math.radians(v["interface_angle"])) / v["friction_partial_factor"]
    else:
        if v["area"] is None or v["undrained_strength"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a base below the water table needs area and undrained_strength.",
                hint="Take the area that is in contact, and lower the strength for cyclic loading where needed.",
            )
        friction = v["area"] * v["undrained_strength"] / v["strength_partial_factor"]
    passive = 0.3 * v["passive_resistance"]
    total = friction + passive
    use = 100.0 * push / total
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("sliding", f"The footing slides: the shear force is {use:.4g} % of the resistance.")
    if passive > 0.0:
        ctx.warn(
            "contact_needed",
            "The passive pressure counts only with compacted fill, a wall driven into the soil, or concrete cast against a clean vertical face.",
        )
    return {
        "utilization": use,
        "resistance": total,
        "base_resistance": friction,
        "passive_part": passive,
        "missing_resistance": max(push - total, 0.0),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Sliding of a footing in an earthquake (Eurocode 8)",
        version="1.0.0",
        summary="Design sliding resistance of a footing in the seismic situation from friction or undrained strength at the base and at most 30 % of the passive earth pressure, to EN 1998-5.",
        keywords=(
            "seismic sliding",
            "EN 1998-5",
            "Eurocode 8",
            "footing sliding",
            "passive earth pressure 30 %",
            "抗震滑移",
            "欧标抗震",
            "基础抗滑移",
            "被动土压力",
        ),
        inputs=(
            positive("shear", "Design horizontal force at the base in the seismic situation.", "kN", "V_Ed"),
            Param(
                "base",
                "Level of the base: above the water table friction resists, below it the undrained strength.",
                kind="choice",
                choices=("above_water", "below_water"),
            ),
            positive(
                "vertical_load",
                "Design vertical load at the base, for a base above the water table.",
                "kN",
                "N_Ed",
                False,
            ),
            Param(
                "interface_angle",
                "Friction angle between base and soil, characteristic.",
                unit="deg",
                symbol="δ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=45.0,
            ),
            positive("area", "Base area in contact, for a base below the water table.", "m**2", "A", False),
            positive("undrained_strength", "Undrained strength of the soil, characteristic.", "kPa", "c_u", False),
            zero(
                "passive_resistance",
                "Full passive earth pressure in front of the footing, design value.",
                "kN",
                "E_pd",
                "earth pressure left out, on the safe side",
            ),
            positive(
                "friction_partial_factor",
                "Partial factor on tan δ.",
                "1",
                "γ_φ",
                False,
                default=1.25,
                default_reason="value that EN 1998-5, 3.1(3) recommends",
                hard_max=3.0,
            ),
            positive(
                "strength_partial_factor",
                "Partial factor on the undrained strength.",
                "1",
                "γ_cu",
                False,
                default=1.4,
                default_reason="value that EN 1998-5, 3.1(3) recommends",
                hard_max=3.0,
            ),
        ),
        outputs=(
            Output("utilization", "Shear force over the resistance.", "percent", "η"),
            Output("resistance", "Design resistance against sliding.", "kN", "R_d"),
            Output("base_resistance", "Part from the base.", "kN", "F_Rd"),
            Output("passive_part", "Part from the earth pressure in front, 30 % of the full one.", "kN", "E_30"),
            Output("missing_resistance", "Resistance that is missing.", "kN", "ΔR"),
        ),
        formulas=(
            "above water: F_Rd = N_Ed·tan δ/γ_φ",
            "below water: F_Rd = A·c_u/γ_cu",
            "E_30 = 0.3·E_pd, R_d = F_Rd + E_30, η = V_Ed/R_d",
        ),
        assumptions=("The partial factors are the recommended ones. The National Annex may set others.",),
        limitations=(
            SCOPE,
            "Some sliding may be tolerated above the water table if the soil keeps its strength and no pipes or cables suffer (5.4.1.1(7)).",
            "EN 1997-1, 6.5.3 has further rules for the interface angle and for undrained sliding.",
            "The seismic bearing capacity is a separate check (Annex F of the standard).",
        ),
        sources=(
            en1998(
                "3.1(3), 5.3.2(3) and 5.4.1.1, expressions 5.1 and 5.2",
                "Friction, undrained resistance and the share of the passive pressure.",
            ),
        ),
        related=(
            "mechanical/C-2401",
            "mechanical/C-2501",
            "mechanical/C-2007",
            "mechanical/C-2402",
        ),
        formula=_formula,
    )
)
