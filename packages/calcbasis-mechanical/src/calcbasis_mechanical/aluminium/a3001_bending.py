"""mechanical/A-3001 — bending strength of an aluminium section (GB 50429-2007)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._gb50429 import GB_NOTE, HARDENING, STRENGTH, bad, choice, gb50429, load, need, passes, positive

CALC_ID = "mechanical/A-3001"
# Table 6.1.1 for weak hardening: γ_x (or γ_x1, γ_x2 at the two edges), γ_y. Strong hardening gives 1.0 throughout,
# except 1.05 for a solid round bar.
SHAPE = {
    "i_section": (1.0, 1.0, 1.05),
    "double_channel": (1.0, 1.0, 1.05),
    "lipped_i_section": (1.0, 1.0, 1.0),
    "box": (1.0, 1.0, 1.0),
    "tube": (1.0, 1.0, 1.0),
    "cross": (1.05, 1.05, 1.05),
    "channel": (1.0, 1.05, 1.0),
    "tee": (1.0, 1.05, 1.05),
    "solid_round": (1.10, 1.10, 1.10),
}


def _formula(v, ctx):
    section, strong = v["section"], v["hardening"] == "strong"
    one, two, side = SHAPE[section]
    if strong:
        one = two = side = 1.05 if section == "solid_round" else 1.0
    m_x, m_y, strength = v["moment_x"] * 1.0e6, v["moment_y"] * 1.0e6, v["design_strength"]
    stress = {"flange_edge": m_x / (one * v["modulus_x"])}
    if section in ("channel", "tee"):
        second = need(v, "modulus_x_tip", "A channel or tee", "Enter the modulus of the free tips of the section.")
        stress["tip_edge"] = m_x / (two * second)
    elif v["modulus_x_tip"] is not None:
        raise bad("modulus_x_tip is only for a channel or a tee.", "Leave it out and enter the smaller modulus_x.")
    lateral = 0.0
    if m_y > 0.0:
        lateral = m_y / (side * need(v, "modulus_y", "Bending about y"))
    high = max(stress.values()) + lateral
    passes(ctx, high / strength, "The section")
    out = {
        "utilization": high / strength,
        "stress": high,
        "stress_x": max(stress.values()),
        "stress_y": lateral,
        "resistance_x": min(one * v["modulus_x"], two * (v["modulus_x_tip"] or v["modulus_x"])) * strength / 1.0e6,
        "shape_factor_x": one,
        "shape_factor_y": side,
    }
    if section in ("channel", "tee"):
        out["shape_factor_tip"] = two
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bending strength of an aluminium section (GB 50429)",
        version="1.0.0",
        summary=(
            "Strength of an aluminium section in bending about one or two axes by GB 50429-2007, with the factors for "
            "partial yielding of nine section shapes and the effective net section moduli."
        ),
        keywords=(
            "aluminium beam bending strength",
            "aluminum section bending check",
            "plastic development factor aluminium",
            "铝合金受弯构件 强度",
            "铝合金梁 抗弯强度",
            "截面塑性发展系数 铝合金",
        ),
        inputs=(
            choice(
                "section",
                "Shape of the section; x is the strong axis, y the axis of symmetry of a channel or tee.",
                *SHAPE,
            ),
            HARDENING,
            STRENGTH,
            load("moment_x", "Design moment about x.", "kN*m", "M_x"),
            load("moment_y", "Design moment about y.", "kN*m", "M_y"),
            positive(
                "modulus_x",
                "Effective net section modulus about x: the smaller one, or the one at the web of a channel or the "
                "flange of a tee.",
                "mm**3",
                "W_x1",
            ),
            positive(
                "modulus_x_tip",
                "Effective net section modulus at the free tips of a channel or tee.",
                "mm**3",
                "W_x2",
                required=False,
            ),
            positive("modulus_y", "Effective net section modulus about y.", "mm**3", "W_y", required=False),
        ),
        outputs=(
            Output("utilization", "Stress over design strength.", "1", "U"),
            Output("stress", "Largest bending stress with the shape factors.", "MPa", "σ"),
            Output("resistance_x", "Moment that the section carries about x alone.", "kN*m", "M_Rx"),
            Output("stress_x", "Part from bending about x.", "MPa", "σ_x", intermediate=True),
            Output("stress_y", "Part from bending about y.", "MPa", "σ_y", intermediate=True),
            Output("shape_factor_x", "Shape factor about x.", "1", "γ_x1", intermediate=True),
            Output("shape_factor_tip", "Shape factor at the free tips.", "1", "γ_x2", intermediate=True),
            Output("shape_factor_y", "Shape factor about y.", "1", "γ_y", intermediate=True),
        ),
        formulas=(
            "σ_x = M_x/(γ_x1·W_x1), for a channel or tee also M_x/(γ_x2·W_x2); the larger one counts",
            "σ_y = M_y/(γ_y·W_y), σ = σ_x + σ_y, U = σ/f",
            "M_Rx = f·min(γ_x1·W_x1, γ_x2·W_x2)",
        ),
        assumptions=(
            "The section moduli already include local buckling, heat-affected zones and holes.",
            "The largest stresses about both axes are added, as if they met in one corner. This is on the safe side "
            "for a tube, a tee and a channel.",
        ),
        limitations=(
            GB_NOTE,
            "A beam without side supports can tilt first: check A-3002 and A-3004.",
            "Shear (A-3401) and deflection (A-1002) are separate checks.",
        ),
        sources=(gb50429("6.1.1 and table 6.1.1", "Bending check and shape factors."),),
        related=("mechanical/A-3002", "mechanical/A-3401", "mechanical/A-1002"),
        formula=_formula,
    )
)
