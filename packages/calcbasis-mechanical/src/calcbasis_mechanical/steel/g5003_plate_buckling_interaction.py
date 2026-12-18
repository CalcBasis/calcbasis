"""mechanical/G-5003 — interaction of compression, bending and shear in the elastic buckling of a plate."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-5003"

THEORY = Source(
    title="Buckling of plates under combined loading (Bleich, Buckling Strength of Metal Structures; Gerard & "
    "Becker, Handbook of Structural Stability Part I, NACA TN 3781; Timoshenko & Gere, Theory of Elastic "
    "Stability)",
    license_status="public_domain",
    note="Interaction of stress ratios R = applied stress / critical stress of that component alone: "
    "compression and shear R_c + R_s² = 1; bending and shear R_b² + R_s² = 1; all three "
    "R_c + R_b² + R_s² = 1.",
)


def load_factor(rc: float, rb: float, rs: float) -> float:
    """Factor α on all stresses at which α·R_c + α²·(R_b² + R_s²) = 1."""
    quad = rb**2 + rs**2
    if quad == 0.0:
        return 1.0 / rc
    return (-rc + math.sqrt(rc**2 + 4.0 * quad)) / (2.0 * quad)


def _formula(v, ctx):
    pairs = (
        ("compression", "critical_compression"),
        ("bending", "critical_bending"),
        ("shear", "critical_shear"),
    )
    ratios = []
    for stress, critical in pairs:
        s, c = v[stress], v[critical]
        if s > 0.0 and c is None:
            raise CalcError(
                "missing_input",
                f"{stress} is given without {critical}.",
                hint=f"Give {critical}, the elastic critical stress for that component acting alone "
                "(G-5001 for compression and bending, G-5002 for shear).",
            )
        ratios.append(s / c if s > 0.0 else 0.0)
    rc, rb, rs = ratios
    if rc == rb == rs == 0.0:
        raise CalcError(
            "invalid_value",
            "No stress is given.",
            hint="Give at least one of compression, bending and shear.",
        )
    total = rc + rb**2 + rs**2
    alpha = load_factor(rc, rb, rs)
    if total > 1.0:
        ctx.warn(
            "elastic_buckling",
            f"The interaction sum is {total:.2f}, above 1: the plate buckles elastically under these "
            "stresses. It may still carry them in the post-buckling range, which needs an effective "
            "width or tension field check.",
        )
    return {
        "interaction": total,
        "load_factor": alpha,
        "compression_ratio": rc,
        "bending_ratio": rb,
        "shear_ratio": rs,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Plate buckling under combined compression, bending and shear",
        version="1.0.0",
        summary=(
            "Checks a plate panel against elastic buckling when compression, in-plane bending and shear act "
            "together, using the classical interaction R_c + R_b² + R_s² ≤ 1 of the ratios of each applied "
            "stress to its own critical stress. Returns the interaction sum and the factor by which all "
            "stresses can be multiplied before the panel buckles."
        ),
        keywords=(
            "plate buckling interaction",
            "combined compression and shear buckling",
            "bending and shear buckling of web",
            "stress ratio interaction",
            "web panel combined loading",
            "板屈曲相关公式",
            "压弯剪共同作用",
            "腹板局部稳定",
            "屈曲相关方程",
            "复合应力屈曲",
        ),
        inputs=(
            Param(
                "compression",
                "Uniform compressive stress on the panel.",
                unit="MPa",
                symbol="σ_c",
                hard_min=0.0,
                default=0.0,
                default_reason="No uniform compression unless a value is given.",
            ),
            Param(
                "bending",
                "Largest bending stress at the edge of the panel (pure bending component).",
                unit="MPa",
                symbol="σ_b",
                hard_min=0.0,
                default=0.0,
                default_reason="No bending unless a value is given.",
            ),
            Param(
                "shear",
                "Shear stress on the panel.",
                unit="MPa",
                symbol="τ",
                hard_min=0.0,
                default=0.0,
                default_reason="No shear unless a value is given.",
            ),
            Param(
                "critical_compression",
                "Critical stress of the panel under uniform compression alone.",
                unit="MPa",
                symbol="σ_c,cr",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "critical_bending",
                "Critical stress of the panel under pure bending alone.",
                unit="MPa",
                symbol="σ_b,cr",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "critical_shear",
                "Critical stress of the panel under shear alone.",
                unit="MPa",
                symbol="τ_cr",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("interaction", "Interaction sum; the panel is stable when it does not exceed 1.", "1", "Σ"),
            Output("load_factor", "Factor on all three stresses at which the panel buckles.", "1", "α_cr"),
            Output("compression_ratio", "Compression divided by its critical stress.", "1", "R_c", intermediate=True),
            Output("bending_ratio", "Bending stress divided by its critical stress.", "1", "R_b", intermediate=True),
            Output("shear_ratio", "Shear stress divided by its critical stress.", "1", "R_s", intermediate=True),
        ),
        formulas=(
            "R_c = σ_c/σ_c,cr",
            "R_b = σ_b/σ_b,cr",
            "R_s = τ/τ_cr",
            "Σ = R_c + R_b² + R_s²",
            "α_cr·R_c + α_cr²·(R_b² + R_s²) = 1",
        ),
        assumptions=(
            "Each critical stress is that of the same panel under that stress component acting alone, with "
            "the same edge conditions.",
            "A linear stress distribution across the panel is split into a uniform part and a pure bending "
            "part before entry.",
        ),
        limitations=(
            "Elastic buckling only. Design codes use their own interaction formulas and reduction factors; "
            "this is the classical theoretical check.",
            "Tension is not covered: a tensile stress raises the buckling stresses of the other components "
            "and may be ignored conservatively.",
        ),
        sources=(THEORY,),
        related=("mechanical/G-5001", "mechanical/G-5002"),
        formula=_formula,
    )
)
