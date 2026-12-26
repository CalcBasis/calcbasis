"""mechanical/J-8401 — timber-concrete composite beam, gamma method (Eurocode 5)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ..foundations._codes import en1992
from ._common import EC5_SCOPE, en1995, en1995_bridge, wrong

CALC_ID = "mechanical/J-8401"


def _formula(v, ctx):
    slab, wood, breadth, length = v["slab_thickness"], v["beam_depth"], v["beam_width"], 1000.0 * v["span"]
    side = (v["beam_spacing"] - breadth) / 2.0
    if side < 0.0:
        raise wrong(CALC_ID, "beam_spacing is below the width of the beam.", "Measure it from centre to centre.")
    width = breadth + 2.0 * min(0.2 * side + 0.1 * length, 0.2 * length, side)
    stiff_1, stiff_2 = v["concrete_modulus"] * width * slab, v["timber_modulus"] * breadth * wood
    joint = 1.0 / (1.0 + math.pi**2 * stiff_1 * v["connector_spacing"] / (v["slip_modulus"] * length**2))
    apart = slab / 2.0 + v["gap"] + wood / 2.0
    low = joint * stiff_1 * apart / (joint * stiff_1 + stiff_2)
    high = apart - low
    total = stiff_1 * (slab**2 / 12.0 + joint * high**2) + stiff_2 * (wood**2 / 12.0 + low**2)
    curve, slope = 1e6 * v["moment"] / total, 1000.0 * v["shear"] / total
    mean, edge = joint * v["concrete_modulus"] * high * curve, 0.5 * v["concrete_modulus"] * slab * curve
    pulled = max(slab / 2.0 - joint * high, 0.0)
    if pulled > 1e-9:
        ctx.warn(
            "cracked_concrete",
            "The bottom of the concrete is in tension and cracks. Count only the part in compression as slab_thickness "
            "with the rest as gap, or take 40 % of the stiffness for the cracked part with crack reinforcement.",
        )
    below = min(wood / 2.0 + low, wood)
    return {
        "slab_width": width,
        "joint_factor": joint,
        "effective_stiffness": total / 1e9,
        "concrete_top": -mean - edge,
        "concrete_bottom": edge - mean,
        "timber_axial": v["timber_modulus"] * low * curve,
        "timber_bending": 0.5 * v["timber_modulus"] * wood * curve,
        "timber_shear": v["timber_modulus"] * below * (wood / 2.0 + low - below / 2.0) * slope,
        "connector_force": joint * stiff_1 * high * v["connector_spacing"] * slope / 1000.0,
        "cracked_depth": pulled,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Timber-concrete composite beam, gamma method (Eurocode 5)",
        version="1.0.0",
        summary="Effective width of the slab, effective stiffness, stresses in concrete and timber, and the force on one connector of a timber joist with a concrete slab.",
        keywords=(
            "timber-concrete composite",
            "TCC floor",
            "gamma method",
            "screws",
            "slip modulus",
            "effective stiffness",
            "木-混凝土组合梁",
            "组合楼盖",
            "γ法",
            "螺钉",
            "EN 1995-2",
            "Eurocode 5",
            "EN 1995-1-1",
            "timber",
            "木结构",
        ),
        inputs=(
            Param(
                "beam_spacing",
                "Distance between the beams.",
                unit="mm",
                symbol="e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "slab_thickness",
                "Thickness of the concrete.",
                unit="mm",
                symbol="h_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "gap",
                "Thickness of boards between concrete and beam.",
                unit="mm",
                symbol="t",
                required=False,
                default=0.0,
                default_reason="concrete on the beam",
                hard_min=0.0,
            ),
            Param(
                "beam_width",
                "Width of the timber beam.",
                unit="mm",
                symbol="b_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "beam_depth",
                "Depth of the timber beam.",
                unit="mm",
                symbol="h_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "concrete_modulus",
                "Modulus of elasticity of the concrete, with creep for the final state.",
                unit="MPa",
                symbol="E_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "timber_modulus",
                "Modulus of elasticity of the timber, with creep for the final state.",
                unit="MPa",
                symbol="E_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "connector_spacing",
                "Spacing of the connectors, all rows put in one. With a varied spacing 0.75 of the least and 0.25 of the largest.",
                unit="mm",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "slip_modulus",
                "Slip modulus of one connector: K_ser for deflection, K_u for strength.",
                unit="N/mm",
                symbol="K",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("span", "Span of the simple beam.", unit="m", symbol="l", hard_min=0.0, hard_min_exclusive=True),
            Param("moment", "Design moment.", unit="kN*m", symbol="M", hard_min=0.0, hard_min_exclusive=True),
            Param("shear", "Design shear force.", unit="kN", symbol="V", hard_min=0.0),
        ),
        outputs=(
            Output("slab_width", "Effective width of the slab.", "mm", "b_1"),
            Output("joint_factor", "Share of the full composite action of the slab.", "1", "γ_1"),
            Output("effective_stiffness", "Effective bending stiffness.", "kN*m**2", "EI_ef"),
            Output("concrete_top", "Stress at the top of the concrete, compression below 0.", "MPa", "σ_1,t"),
            Output("concrete_bottom", "Stress at the bottom of the concrete.", "MPa", "σ_1,b"),
            Output("timber_axial", "Tension in the middle of the timber.", "MPa", "σ_2"),
            Output("timber_bending", "Bending part at the edge of the timber.", "MPa", "σ_m,2"),
            Output("timber_shear", "Largest shear stress in the timber.", "MPa", "τ_2"),
            Output("connector_force", "Force on one connector.", "kN", "F_1"),
            Output("cracked_depth", "Depth of the concrete in tension.", "mm", "h_t"),
        ),
        formulas=(
            "b_1 = b_2 + 2·min(0.2·b_i + 0.1·l, 0.2·l, b_i), b_i = (e - b_2)/2",
            "γ_1 = 1/(1 + π²·E_1·A_1·s/(K·l²))",
            "a_2 = γ_1·E_1·A_1·a/(γ_1·E_1·A_1 + E_2·A_2), a_1 = a - a_2, a = h_1/2 + t + h_2/2",
            "EI_ef = E_1·I_1 + γ_1·E_1·A_1·a_1² + E_2·I_2 + E_2·A_2·a_2²",
            "concrete: σ = (-γ_1·E_1·a_1 ± 0.5·E_1·h_1)·M/EI_ef",
            "timber: σ_2 = E_2·a_2·M/EI_ef, σ_m,2 = 0.5·E_2·h_2·M/EI_ef",
            "F_1 = γ_1·E_1·A_1·a_1·s·V/EI_ef, τ_2 = 0.5·E_2·(h_2/2 + a_2)²·V/EI_ef",
        ),
        assumptions=(
            "Simple beam, elastic parts and connectors, and a load that follows a sine or an even load.",
            "Friction and bond between concrete and timber do not count.",
        ),
        limitations=(
            EC5_SCOPE,
            "Shrinkage of the concrete adds stress and deflection that are not in the result.",
            "Check the start and the end of the life: with creep the timber carries more and the concrete less. Divide the moduli and the slip modulus by their creep factors.",
            "The timber is wet while the concrete hardens and needs props until then.",
            "Take the slip modulus of the connector from its approval. For screws through a gap it is lower.",
        ),
        sources=(
            en1995("Annex B, 9.1.3", "Equations B.1 to B.10 with the slab as part 1."),
            en1995_bridge("5.3", "Effective width, no friction, cracks in the concrete."),
            en1992("5.3.2.1", "Equations 5.7, 5.7a and 5.7b, effective width of the flanges."),
        ),
        related=(
            "mechanical/J-6503",
            "mechanical/J-7213",
            "mechanical/J-7208",
            "mechanical/J-9202",
        ),
        formula=_formula,
    )
)
