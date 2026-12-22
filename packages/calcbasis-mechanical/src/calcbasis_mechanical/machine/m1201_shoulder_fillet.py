"""mechanical/M-1201 — stress concentration at the shoulder fillet of a round bar."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._drive import positive
from ._notch import FE_MODEL, LOADS, notch

CALC_ID = "mechanical/M-1201"


def _formula(v, ctx):
    return notch(CALC_ID, v, ctx, "step")


register(
    Calculation(
        id=CALC_ID,
        name="Stress concentration at a shaft shoulder fillet",
        version="1.0.0",
        summary="Stress concentration factors for tension, bending and torsion at the fillet between two diameters of a round shaft, with the highest stresses from the loads.",
        keywords=(
            "shoulder fillet",
            "stepped shaft stress concentration",
            "Kt shaft shoulder",
            "fillet radius stress concentration",
            "stress concentration factor shaft",
            "Peterson",
            "轴肩圆角",
            "阶梯轴应力集中",
            "轴肩应力集中系数",
            "圆角应力集中",
            "过渡圆角",
        ),
        inputs=(
            positive("small_diameter", "Diameter of the thinner part of the shaft.", "mm", "d"),
            positive("large_diameter", "Diameter of the thicker part of the shaft.", "mm", "D"),
            positive("notch_radius", "Radius of the fillet between the two.", "mm", "r"),
            *LOADS,
        ),
        outputs=(
            Output("tension_factor", "Stress concentration factor for pull or push.", "1", "K_t"),
            Output("bending_factor", "Stress concentration factor for bending.", "1", "K_b"),
            Output("torsion_factor", "Stress concentration factor for torsion.", "1", "K_τ"),
            Output("tension_stress", "Nominal stress of the axial force in the diameter d.", "MPa", "σ_t"),
            Output("bending_stress", "Nominal bending stress in the diameter d.", "MPa", "σ_b"),
            Output("torsion_stress", "Nominal shear stress in the diameter d.", "MPa", "τ"),
            Output("tension_peak", "Highest stress from the axial force.", "MPa", "σ_tk"),
            Output("bending_peak", "Highest stress from bending.", "MPa", "σ_bk"),
            Output("torsion_peak", "Highest shear stress.", "MPa", "τ_k"),
            Output("equivalent_peak", "Equivalent stress (von Mises) of all loads together.", "MPa", "σ_v"),
            Output("yield_safety", "Yield strength over equivalent stress.", "1", "S_F"),
            Output("radius_ratio", "Radius over small diameter.", "1", "r/d"),
            Output("diameter_ratio", "Large over small diameter.", "1", "D/d"),
        ),
        formulas=(
            "K_t, K_b, K_τ = f(r/d, D/d), own finite element results between 0.01 ≤ r/d ≤ 0.5 and 1.01 ≤ D/d ≤ 3",
            "σ_t = 4·F/(π·d²), σ_b = 32·M/(π·d³), τ = 16·T/(π·d³)",
            "σ_tk = K_t·σ_t, σ_bk = K_b·σ_b, τ_k = K_τ·τ",
            "σ_v = √((|σ_tk| + σ_bk)² + 3·τ_k²), S_F = R_e/σ_v",
        ),
        assumptions=(
            "Elastic material with Poisson's ratio 0.3, long bar on both sides of the notch.",
            "The fillet is a quarter circle; where it is larger than the step, it ends at the edge of the shoulder.",
            "The highest stresses of the three loads are added as if they sat at the same point, on the safe side.",
        ),
        limitations=(
            "The factors hold for steady elastic stress. For fatigue, reduce them with the notch sensitivity, mechanical/M-1208.",
            "An undercut, a groove or a press fit next to the shoulder changes the stress and is not covered.",
            "A narrow collar gives lower factors than the long thick part assumed here.",
            "DIN 743-2 was not read; its factors are fits to other results and may differ by several percent.",
        ),
        sources=(FE_MODEL,),
        related=("mechanical/M-1202", "mechanical/M-1208", "mechanical/M-2007"),
        formula=_formula,
    )
)
