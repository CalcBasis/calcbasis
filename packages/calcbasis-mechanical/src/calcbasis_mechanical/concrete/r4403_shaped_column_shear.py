"""mechanical/R-4403 — Shear strength of specially shaped columns (JGJ 149)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ..foundations._gb import positive
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    STIRRUP_STEEL,
    gb50010,
    stirrup_strength,
)
from ._prestress import signed
from ._shaped import GAMMA_SHAPED, QUAKE, SCOPE_SHAPED, TIES, jgj149

CALC_ID = "mechanical/R-4403"


def _formula(v, ctx):
    grade, b, h0 = v["concrete"], v["limb_thickness"], v["effective_depth"]
    fc, ft = CONCRETE[grade][:2]
    quake = v["seismic"] == "yes"
    if (v["shear_ratio"] is None) == (v["clear_height"] is None):
        raise CalcError(
            "invalid_value" if v["shear_ratio"] is not None else "missing_input",
            f"{CALC_ID}: give shear_ratio or clear_height, one of them.",
            hint="clear_height is enough when the moment is zero somewhere within the storey.",
        )
    ratio = v["shear_ratio"] if v["shear_ratio"] is not None else 500.0 * v["clear_height"] / h0
    if quake and ratio < 1.5 * (1.0 - 1e-9):
        ctx.warn("short_column", "The shear span ratio should be 1.5 at least with earthquakes (6.2.1).")
    if b * h0 > v["area"] * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the limb is larger than the whole section.",
            hint="area is the area of all limbs, in mm².",
        )
    if b < 200.0:
        ctx.warn("thin_limb", "The limbs should be 200 mm thick at least (6.1.4).")
    used = min(max(ratio, 1.0), 3.0)
    gamma = GAMMA_SHAPED if quake else 1.0
    share = (0.20 if ratio > 2.0 else 0.15) if quake else 0.25
    top = share * fc * b * h0 / gamma / 1000.0
    concrete = (1.05 if quake else 1.75) / (used + 1.0) * ft * b * h0 / 1000.0
    steel = (
        stirrup_strength(v["stirrup_steel"])
        * v["tie_legs"]
        * math.pi
        * v["tie_diameter"] ** 2
        / 4.0
        / v["tie_spacing"]
        * h0
        / 1000.0
    )
    force = v["force"]
    if force >= 0.0:
        axial = (0.056 if quake else 0.07) * min(force, 0.3 * fc * v["area"] / 1000.0)
        total = concrete + steel + axial
    else:
        axial = 0.2 * force
        total = max(concrete + steel + axial, steel)
        if steel < 0.36 * ft * b * h0 / 1000.0 * (1.0 - 1e-9):
            ctx.warn("few_ties_in_tension", "With tension the ties must carry 0.36·f_t·b_c·h_c0 at least (5.2.2).")
    strength = min(total / gamma, top)
    use = 100.0 * v["shear"] / strength
    if v["shear"] > top * (1.0 + 1e-9):
        ctx.warn("section_too_small", "The shear force is above the limit of the section. More ties do not help.")
    elif use > 100.0 * (1.0 + 1e-9):
        ctx.warn("too_weak", "The column is too weak in shear. Use more ties or a thicker limb.")
    return {
        "utilization": use,
        "strength": strength,
        "section_limit": top,
        "concrete_part": concrete / gamma,
        "tie_part": steel / gamma,
        "axial_part": axial / gamma,
        "shear_ratio_used": used,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shear strength of specially shaped columns (JGJ 149)",
        version="1.0.0",
        summary="Shear strength of an L-, T-, cross- or Z-shaped column in the direction of one of its limbs, with the axial force, the ties and the limit of the section, with or without an earthquake, to JGJ 149.",
        keywords=(
            "specially shaped column",
            "shear strength",
            "L-shaped column",
            "ties",
            "axial force",
            "shear span ratio",
            "异形柱",
            "斜截面受剪",
            "柱肢",
            "剪跨比",
            "受剪截面",
            "JGJ 149",
        ),
        inputs=(
            positive("shear", "Shear force in the direction of the limb, design value.", "kN", "V_c"),
            signed(
                "force",
                "Axial force that belongs to the shear force. Compression above zero, tension below zero.",
                "kN",
                "N",
            ),
            positive("limb_thickness", "Thickness of the limb in the direction of the shear force.", "mm", "b_c"),
            positive(
                "effective_depth",
                "Effective depth of this limb. For the flanges of a Z take h_c + h'_c − h_f − a_s.",
                "mm",
                "h_c0",
            ),
            positive("area", "Area of the whole section, all limbs.", "mm**2", "A"),
            CONCRETE_GRADE,
            STIRRUP_STEEL,
            *TIES,
            positive("shear_ratio", "Shear span ratio M_c/(V_c·h_c0).", "1", "λ", False),
            positive("clear_height", "Clear height of the column, for λ = H_n/(2·h_c0).", "m", "H_n", False),
            QUAKE,
        ),
        outputs=(
            Output("utilization", "Shear force over strength.", "percent", "η"),
            Output("strength", "Shear strength.", "kN", "V_u"),
            Output("section_limit", "Limit of the section.", "kN", "V_max"),
            Output("concrete_part", "Part of the concrete.", "kN", "V_t"),
            Output("tie_part", "Part of the ties.", "kN", "V_s"),
            Output("axial_part", "Part of the axial force, below zero for tension.", "kN", "V_N"),
            Output("shear_ratio_used", "Shear span ratio in the formula.", "1", "λ_u"),
        ),
        formulas=(
            "V_u = min((V_t + V_s + V_N)/γ_RE, V_max), γ_RE = 0.85 with an earthquake, otherwise 1",
            "V_t = 1.75/(λ + 1)·f_t·b_c·h_c0, with an earthquake 1.05/(λ + 1)·f_t·b_c·h_c0; 1 ≤ λ ≤ 3",
            "V_s = f_yv·A_sv/s·h_c0, A_sv = n·π·d_v²/4",
            "Compression: V_N = 0.07·N, with an earthquake 0.056·N; N ≤ 0.3·f_c·A",
            "Tension: V_N = −0.2·|N|, but V_u ≥ V_s/γ_RE and V_s ≥ 0.36·f_t·b_c·h_c0",
            "V_max = 0.25·f_c·b_c·h_c0; with an earthquake 0.20 (λ > 2) or 0.15 (λ ≤ 2) times f_c·b_c·h_c0/γ_RE",
        ),
        assumptions=("Only the limb in the direction of the shear force counts. The crossing limb is left out.",),
        limitations=(
            SCOPE_SHAPED,
            "The shear force with an earthquake must be raised first for the grade of the frame (5.2.3), and by 1.1 for corner columns.",
            "Check both directions, each with its own limb.",
            "Check the volume of the ties near the joints with R-4404.",
        ),
        sources=(
            jgj149("5.2.1 and 5.2.2", "Limit of the section and shear strength."),
            gb50010("4.1.4 and 4.2.3", "Design strengths."),
        ),
        related=(
            "mechanical/R-4303",
            "mechanical/R-4404",
            "mechanical/R-4405",
        ),
        formula=_formula,
    )
)
