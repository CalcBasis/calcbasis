"""mechanical/A-1602 — plate buckling factor under uneven stress (GB 50429-2007)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb50429 import GB_NOTE, bad, choice, gb50429, outside, positive
from ._plates import critical, stress_factor

CALC_ID = "mechanical/A-1602"


def _formula(v, ctx):
    high, low = v["largest_stress"], v["other_stress"]
    if low > high:
        raise bad("other_stress is above largest_stress.", "Enter the largest compression as largest_stress.")
    psi = low / high
    plate = "supported" if v["plate"] == "supported" else "outstand"
    factor = stress_factor(plate, v["plate"] == "outstand_peak_at_support", psi)
    if factor is None:
        raise outside(
            CALC_ID,
            "the code gives no factor for ψ below −1 with one edge held.",
            "Use a finite element buckling analysis.",
        )
    base = 4.0 if plate == "supported" else 0.425
    out = {"buckling_factor": factor, "stress_ratio": psi, "relative_buckling_factor": factor / base}
    if (v["width"] is None) != (v["thickness"] is None):
        raise bad("Only one of width and thickness is given.", "Give both for the buckling stress, or none.")
    if v["width"] is not None:
        out["critical_stress"] = critical(factor, v["width"] / v["thickness"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Buckling factor of aluminium plates under uneven stress (GB 50429)",
        version="1.0.0",
        summary=(
            "Plate buckling factor k of a web or flange of an aluminium section whose stress changes over the width, "
            "by GB 50429-2007, with the elastic buckling stress."
        ),
        keywords=(
            "plate buckling factor stress gradient aluminium",
            "buckling coefficient web in bending aluminum",
            "铝合金板件 局部稳定系数",
            "不均匀受压板件 屈曲系数 铝合金",
        ),
        inputs=(
            choice(
                "plate",
                "Both edges held; or one edge held, with the largest compression at the held edge or at the free edge.",
                "supported",
                "outstand_peak_at_support",
                "outstand_peak_at_free_edge",
            ),
            positive("largest_stress", "Largest compression at an edge.", "MPa", "σ_max"),
            Param("other_stress", "Stress at the other edge: compression positive, tension negative.", "MPa", "σ_min"),
            positive("width", "Flat width of the plate, for the buckling stress.", "mm", "b", required=False),
            positive("thickness", "Thickness of the plate, for the buckling stress.", "mm", "t", required=False),
        ),
        outputs=(
            Output("buckling_factor", "Plate buckling factor.", "1", "k"),
            Output("critical_stress", "Elastic buckling stress.", "MPa", "σ_cr"),
            Output("relative_buckling_factor", "k over its value for even compression.", "1", "k_r"),
            Output("stress_ratio", "Stress ratio.", "1", "ψ", intermediate=True),
        ),
        formulas=(
            "ψ = σ_min/σ_max",
            "both edges held: k = 8.2/(ψ + 1.05) for ψ > 0, 7.81 − 6.29·ψ + 9.78·ψ² for −1 ≤ ψ ≤ 0",
            "both edges held, ψ < −1: k = 5.98·(1 − ψ)²",
            "peak at the held edge: k = 0.578/(ψ + 0.34) for ψ > 0, 1.7 − 5·ψ + 17.1·ψ² for −1 ≤ ψ ≤ 0",
            "peak at the free edge: k = 0.425",
            "σ_cr = k·π²·E/(12·(1 − ν²)·(b/t)²), k_r = k/k_0, k_0 = 4 or 0.425",
        ),
        assumptions=("E = 70000 MPa, ν = 0.3.",),
        limitations=(
            GB_NOTE,
            "Plates with ribs or a lip under uneven stress need a finite element analysis; without one, leave the ribs "
            "out.",
        ),
        sources=(gb50429("5.2.4 and 5.2.5", "Buckling factors for three edge and stress cases."),),
        related=("mechanical/A-1501", "mechanical/A-1601"),
        formula=_formula,
    )
)
