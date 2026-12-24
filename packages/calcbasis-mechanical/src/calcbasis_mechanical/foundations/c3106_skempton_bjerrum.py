"""mechanical/C-3106 — Three-dimensional correction of consolidation settlement (Skempton-Bjerrum)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._gb import SCOPE_FREE, is8009, not_negative, positive, zero
from ._ground import integral

CALC_ID = "mechanical/C-3106"
SCOPE = SCOPE_FREE


def _circle(z):
    """Largest and smallest stress on the axis of a circle of diameter 1, for ν = 0.5 (Boussinesq)."""
    if z <= 0.0:
        return 1.0, 1.0
    root = math.hypot(0.5, z)
    cube = (z / root) ** 3
    return 1.0 - cube, 0.5 * (2.0 - 3.0 * z / root + cube)


def _strip(z):
    angle = 2.0 * math.atan2(0.5, z)
    return (angle + math.sin(angle)) / math.pi, (angle - math.sin(angle)) / math.pi


def _formula(v, ctx):
    ratio = v["clay_thickness"] / v["width"]
    stress = _circle if v["shape"] == "circle" else _strip
    large = integral(lambda z: stress(z)[0], 0.0, ratio, 0.1)
    small = integral(lambda z: stress(z)[1], 0.0, ratio, 0.1)
    alpha, a = small / large, v["pore_pressure_coefficient"]
    share = a if v["shape"] == "circle" else math.sqrt(3.0) / 2.0 * (a - 1.0 / 3.0) + 0.5
    factor = share + alpha * (1.0 - share)
    settlement = factor * v["oedometer_settlement"]
    return {
        "settlement": settlement,
        "correction": factor,
        "stress_ratio": alpha,
        "thickness_ratio": ratio,
        "total_settlement": settlement + v["immediate_settlement"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Three-dimensional correction of consolidation settlement (Skempton-Bjerrum)",
        version="1.0.0",
        summary="Consolidation settlement of clay below a footing from the oedometer settlement, corrected for the pore pressure that the load really causes.",
        keywords=(
            "Skempton-Bjerrum",
            "settlement coefficient",
            "pore pressure coefficient A",
            "consolidation settlement",
            "oedometer settlement",
            "overconsolidated clay",
            "三维固结修正",
            "孔隙水压力系数",
            "固结沉降修正",
            "斯肯普顿",
            "超固结黏土",
            "IS 8009",
        ),
        inputs=(
            not_negative(
                "oedometer_settlement",
                "Settlement from oedometer tests, for example from mechanical/C-3105.",
                "mm",
                "S_oed",
            ),
            Param(
                "shape",
                "Shape of the base. For a square or a short rectangle take the circle of the same area.",
                kind="choice",
                choices=("circle", "strip"),
            ),
            positive("width", "Diameter of the circle or width of the strip.", "m", "B"),
            positive("clay_thickness", "Thickness of the clay below the base.", "m", "H_t"),
            Param(
                "pore_pressure_coefficient",
                "Pore pressure coefficient A from triaxial tests at the working stress. Guide: 1.0 to 1.2 very sensitive clay, 0.7 to 1.0 normally consolidated, 0.5 to 0.7 overconsolidated, 0.2 to 0.5 heavily overconsolidated.",
                unit="1",
                symbol="A",
                hard_min=0.0,
                hard_max=1.2,
            ),
            zero(
                "immediate_settlement",
                "Settlement at once on loading, for example from C-3101.",
                "mm",
                "S_i",
                "only the consolidation then counts",
            ),
        ),
        outputs=(
            Output("settlement", "Consolidation settlement.", "mm", "S_c"),
            Output("correction", "Settlement coefficient.", "1", "λ"),
            Output("stress_ratio", "Smallest over largest stress, summed over the clay.", "1", "α"),
            Output("thickness_ratio", "Clay thickness over the width.", "1", "r_H"),
            Output("total_settlement", "Immediate and consolidation settlement.", "mm", "S_f"),
        ),
        formulas=(
            "α = ∫ σ_3 dz/∫ σ_1 dz over the clay, below the centre",
            "circle: λ = A + α·(1 − A)",
            "strip: N = (√3/2)·(A − 1/3) + 1/2, λ = N + α·(1 − N)",
            "S_c = λ·S_oed, S_f = S_i + S_c",
            "r_H = H_t/B",
        ),
        assumptions=(
            "The clay starts at the base and is saturated and elastic without volume change when the load comes.",
            "The compressibility and A are the same over the depth.",
        ),
        limitations=(
            SCOPE,
            "The values agree with Figure 10 of IS 8009 within about 0.03 in λ.",
            "Table 1 of the code gives ranges for clay types that may serve as λ when A is not known; they are the ranges above, used in the same way.",
            "For clay between sand layers, or a load much wider than the clay, no correction is made.",
        ),
        sources=(
            is8009(
                "9.2.3.1, Figure 10, Table 1; equation 10",
                "Settlement coefficient by A and the thickness of the clay; the curves are worked out here from the elastic stresses.",
            ),
        ),
        related=(
            "mechanical/C-3105",
            "mechanical/C-3101",
            "mechanical/C-3109",
        ),
        formula=_formula,
    )
)
