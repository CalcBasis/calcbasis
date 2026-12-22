"""mechanical/F-3102 — wall thickness of a hydraulic cylinder barrel."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Source, register

from ._common import BORE, pressure
from ._oil import positive

CALC_ID = "mechanical/F-3102"

LAME = Source(
    title="Lamé equations for a thick-walled cylinder with closed ends",
    license_status="own_derivation",
    note="The wall for the maximum shear stress and for the von Mises stress at the bore is solved here from the Lamé "
    "stresses; the results are cross-checked with mechanical/P-209.",
)


def _formula(v, ctx):
    p, s, bore = v["pressure"] / 10.0, v["allowable_stress"], v["bore_diameter"]
    if s <= 2.0 * p:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: at {v['pressure']:g} bar the stress at the bore stays above {s:g} MPa however thick the wall "
            "is. No result is returned.",
            hint="Use a stronger steel or a lower pressure; the allowable stress must be more than twice the pressure.",
        )
    out = {
        "required_wall": bore / 2.0 * (math.sqrt(s / (s - 2.0 * p)) - 1.0),
        "wall_von_mises": bore / 2.0 * (math.sqrt(s / (s - math.sqrt(3.0) * p)) - 1.0),
        "wall_thin": p * bore / (2.0 * s),
    }
    if v["chosen_wall"] is not None:
        ratio = (1.0 + 2.0 * v["chosen_wall"] / bore) ** 2
        out["hoop_stress"] = p * (ratio + 1.0) / (ratio - 1.0)
        out["von_mises_stress"] = math.sqrt(3.0) * p * ratio / (ratio - 1.0)
        out["shear_equivalent_stress"] = 2.0 * p * ratio / (ratio - 1.0)
        if out["shear_equivalent_stress"] > s * (1.0 + 1e-9):
            ctx.warn(
                "wall_too_thin",
                f"The chosen wall gives {out['shear_equivalent_stress']:.0f} MPa (maximum shear), above the allowable "
                f"{s:g} MPa.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic cylinder barrel wall thickness (Lamé)",
        version="1.0.0",
        summary=(
            "Wall a cylinder tube needs for a pressure and an allowable stress from the thick-wall equations of Lamé, "
            "after the maximum shear stress and after von Mises, with the thin-wall value beside it. For a chosen "
            "wall it gives the stresses at the bore."
        ),
        keywords=(
            "cylinder barrel",
            "cylinder tube",
            "wall thickness",
            "Lamé",
            "thick-walled cylinder",
            "hoop stress",
            "缸筒壁厚",
            "缸筒",
            "厚壁圆筒",
            "拉美公式",
            "油缸强度",
        ),
        inputs=(
            BORE,
            pressure("pressure", "Highest pressure in the cylinder, with peaks or the test pressure.", "p"),
            positive(
                "allowable_stress",
                "Allowable stress of the tube: yield strength over the safety factor you choose.",
                "MPa",
                "σ_all",
            ),
            positive("chosen_wall", "Smallest wall of the tube you choose, to check it.", "mm", "t_c", required=False),
        ),
        outputs=(
            Output("required_wall", "Wall after the maximum shear stress, the safer of the two.", "mm", "t"),
            Output("wall_von_mises", "Wall after von Mises.", "mm", "t_M"),
            Output("wall_thin", "Wall after the thin-wall formula, for comparison.", "mm", "t_0"),
            Output("shear_equivalent_stress", "Equivalent stress (maximum shear) in the chosen wall.", "MPa", "σ_T"),
            Output("von_mises_stress", "Von Mises stress in the chosen wall.", "MPa", "σ_M"),
            Output("hoop_stress", "Hoop stress at the bore of the chosen wall.", "MPa", "σ_h"),
        ),
        formulas=(
            "t = (D/2)·(√(σ_all/(σ_all − 2·p)) − 1)",
            "t_M = (D/2)·(√(σ_all/(σ_all − √3·p)) − 1)",
            "t_0 = p·D/(2·σ_all)",
            "σ_T = 2·p·k²/(k² − 1), k = 1 + 2·t_c/D",
            "σ_M = √3·p·k²/(k² − 1)",
            "σ_h = p·(k² + 1)/(k² − 1)",
        ),
        assumptions=(
            "Elastic tube far from its ends, closed ends that load the wall along the axis, pressure inside only.",
        ),
        limitations=(
            "Threads, welds, ports and the end of the tube need their own check, and so does fatigue.",
            "Add the tolerance of the wall and of honing. Tubes that must stay round for the seals often need more.",
        ),
        sources=(LAME,),
        related=("mechanical/P-209", "mechanical/P-208", "mechanical/F-3006"),
        formula=_formula,
    )
)
