"""mechanical/H-1009 — effective conductivity of a two-phase or porous material."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import positive

CALC_ID = "mechanical/H-1009"


MODELS = Source(
    title="FEA-aided investigation of the effective thermal conductivity in a medium with embedded spheres",
    publisher=(
        "A. Toptan, W. Jiang, A. Casagranda, B. W. Spencer, S. R. Novascone and J. D. Hales, Idaho National "
        "Laboratory, INL/JOU-21-62148"
    ),
    year=2021,
    license_status="method_cited",
    section="Section 2, equations 2, 4, 10 to 13, 19 and 20, table 2",
    url="https://inldigitallibrary.inl.gov/sites/sti/sti/Sort_61536.pdf",
    note=("Read for the bounds, the models and their constants, and for their comparison with finite element results."),
)


def _formula(v, ctx):
    k1, k2, share = v["matrix_conductivity"], v["filler_conductivity"], v["filler_fraction"]
    a = k2 / k1
    first = (a + 2.0 + 2.0 * share * (a - 1.0)) / (a + 2.0 - share * (a - 1.0))
    second = (3.0 * a + 2.0 * a * share * (a - 1.0)) / (3.0 * a - share * (a - 1.0))
    part = (3.0 * share - 1.0 + (2.0 - 3.0 * share) / a) / 4.0
    n = 3.0 / v["sphericity"] if a > 100.0 else 3.0
    if a <= 100.0 and v["sphericity"] < 1.0:
        ctx.warn("shape_unused", "The sphericity counts only when the grains conduct over 100 times better.")
    out = {
        "wiener_low": k1 / (1.0 + share * (1.0 / a - 1.0)),
        "wiener_high": k1 * (1.0 + share * (a - 1.0)),
        "isotropic_low": k1 * min(first, second),
        "isotropic_high": k1 * max(first, second),
        "maxwell": k1 * first,
        "bruggeman": k1 * (a * part + math.sqrt((a * part) ** 2 + a / 2.0)),
        "hamilton_crosser": k1 * (a + n - 1.0 - (n - 1.0) * (1.0 - a) * share) / (a + n - 1.0 + (1.0 - a) * share),
        "levy": k1 * _levy(k1, k2, share),
    }
    limit, shape = v["packing_limit"], v["shape_constant"]
    if share > limit:
        ctx.warn("above_packing", "More grains than the densest packing allows: Lewis and Nielsen is left out.")
    else:
        b = (a - 1.0) / (a + shape)
        crowd = 1.0 + share * (1.0 - limit) / limit**2
        if crowd * b * share < 1.0:
            out["lewis_nielsen"] = k1 * (1.0 + shape * b * share) / (1.0 - crowd * b * share)
    if max(a, 1.0 / a) > 10.0 and share > 0.2:
        ctx.warn("models_differ", "With phases so different the models are far apart: measure, or keep to the bounds.")
    return out


def _levy(k1: float, k2: float, share: float) -> float:
    g = (k1 - k2) ** 2 / ((k1 + k2) ** 2 + k1 * k2 / 2.0)
    if g < 1e-9:  # both phases conduct alike: F tends to the share itself
        f = share
    else:
        x = 2.0 / g - 1.0 + 2.0 * share
        f = 4.0 * share / g / (x + math.sqrt(x**2 - 8.0 * share / g))
    return (2.0 * k1 + k2 - 2.0 * (k1 - k2) * f) / (2.0 * k1 + k2 + (k1 - k2) * f)


register(
    Calculation(
        id=CALC_ID,
        name="Effective conductivity of porous and two-phase materials: bounds and models",
        version="1.0.0",
        summary=(
            "Effective thermal conductivity of a material made of a continuous phase with grains, fibres or pores "
            "in it: the bounds of Wiener and of Hashin and Shtrikman, and the models of Maxwell, Bruggeman, "
            "Hamilton and Crosser, Lewis and Nielsen, and Levy side by side."
        ),
        keywords=(
            "effective thermal conductivity",
            "porous material conductivity",
            "Maxwell model conductivity",
            "Hashin Shtrikman bounds",
            "Bruggeman effective medium",
            "filled polymer thermal conductivity",
            "composite conductivity particles",
            "多孔材料导热系数",
            "等效导热系数",
            "两相材料导热系数",
            "填料 导热系数",
            "孔隙率 导热系数",
        ),
        inputs=(
            positive("matrix_conductivity", "Conductivity of the continuous phase.", "W/(m*K)", "k_1"),
            positive("filler_conductivity", "Conductivity of the grains or of what fills the pores.", "W/(m*K)", "k_2"),
            Param(
                "filler_fraction",
                "Share of the volume that the grains or pores take.",
                unit="1",
                symbol="υ_2",
                hard_min=0.0,
                hard_max=0.99,
            ),
            Param(
                "sphericity",
                "Surface of a ball of the same volume over the surface of a grain, for Hamilton and Crosser.",
                unit="1",
                symbol="ψ",
                required=False,
                default=1.0,
                default_reason="round grains",
                hard_min=0.05,
                hard_max=1.0,
            ),
            Param(
                "shape_constant",
                "Constant A of Lewis and Nielsen: 1.5 for balls, 2·L/D along and 0.5 across aligned fibres.",
                unit="1",
                symbol="A",
                required=False,
                default=1.5,
                default_reason="balls",
                hard_min=0.1,
                hard_max=1000.0,
            ),
            Param(
                "packing_limit",
                "Densest packing of the grains, for Lewis and Nielsen.",
                unit="1",
                symbol="υ_m",
                required=False,
                default=0.637,
                default_reason="balls in random close packing",
                hard_min=0.1,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("wiener_low", "Lower bound for any structure: layers across the heat flow.", "W/(m*K)", "k_s"),
            Output("wiener_high", "Upper bound for any structure: layers along the heat flow.", "W/(m*K)", "k_p"),
            Output(
                "isotropic_low", "Lower bound for a material that is the same in all directions.", "W/(m*K)", "k_HSl"
            ),
            Output("isotropic_high", "Upper bound for such a material.", "W/(m*K)", "k_HSu"),
            Output("maxwell", "Maxwell: balls far apart.", "W/(m*K)", "k_M"),
            Output("bruggeman", "Bruggeman: both phases mixed at random.", "W/(m*K)", "k_B"),
            Output("hamilton_crosser", "Hamilton and Crosser: grains of the given sphericity.", "W/(m*K)", "k_HC"),
            Output("lewis_nielsen", "Lewis and Nielsen, up to the densest packing.", "W/(m*K)", "k_LN"),
            Output("levy", "Levy.", "W/(m*K)", "k_L"),
        ),
        formulas=(
            "α = k_2/k_1",
            "k_s = k_1/[1 + υ_2·(1/α − 1)], k_p = k_1·[1 + υ_2·(α − 1)]",
            (
                "k_a = k_1·[α + 2 + 2·υ_2·(α − 1)]/[α + 2 − υ_2·(α − 1)], k_b = k_1·[3·α + 2·α·υ_2·(α − 1)]/[3·α − "
                "υ_2·(α − 1)]; k_HSl the smaller, k_HSu the larger"
            ),
            "k_M = k_1·{1 + 3·υ_2/[(α + 2)/(α − 1) − υ_2]}",
            "k_B = k_1·{α·A_B + √(α²·A_B² + α/2)}, A_B = (1/4)·{3·υ_2 − 1 + [2 − 3·υ_2]/α}",
            ("k_HC = k_1·[α + n − 1 − (n − 1)·(1 − α)·υ_2]/[α + n − 1 + (1 − α)·υ_2], n = 3/ψ for α > 100, else n = 3"),
            "k_LN = k_1·(1 + A·B·υ_2)/(1 − ψ_m·B·υ_2), B = (α − 1)/(α + A), ψ_m = 1 + υ_2·(1 − υ_m)/υ_m²",
            (
                "k_L = k_1·[2·k_1 + k_2 − 2·(k_1 − k_2)·F]/[2·k_1 + k_2 + (k_1 − k_2)·F], F = (1/2)·{2/G − 1 + 2·υ_2 "
                "− √[(2/G − 1 + 2·υ_2)² − 8·υ_2/G]}, G = (k_1 − k_2)²/[(k_1 + k_2)² + k_1·k_2/2]"
            ),
        ),
        assumptions=(
            "Heat passes by conduction only, through two phases that touch without a resistance.",
            "The grains are small against the thickness of the body.",
            (
                "The conductivity of a pore is the value of its filling, with radiation and gas movement inside it "
                "included by the user."
            ),
        ),
        limitations=(
            (
                "The bounds are strict; the models are not. In the comparison with finite elements in the source, "
                "Bruggeman and Levy came closest for balls up to dense packing."
            ),
            (
                "Fibres and flat grains with a direction, and grains that touch and form paths, can lie outside the "
                "isotropic bounds."
            ),
            "Damp material conducts far more: water in the pores is a third phase.",
            (
                "Hamilton and Crosser give the sphericity only a meaning when the grains conduct more than 100 times "
                "better than the matrix."
            ),
        ),
        sources=(MODELS,),
        related=(
            "mechanical/H-1005",
            "mechanical/H-1008",
            "mechanical/H-3305",
            "mechanical/H-9004",
        ),
        formula=_formula,
    )
)
