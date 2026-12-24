"""mechanical/R-4601 — Axial force and moment strength of a column (ACI 318-95)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._abroad import (
    COLUMN_SHAPE,
    column_shape,
)
from ._aci import (
    E_STEEL,
    FC,
    FY,
    GRADE_60,
    SCOPE_CODES,
    aci318,
    aci_beta,
    balanced,
    check_range,
)

CALC_ID = "mechanical/R-4601"
KINDS = {"ties": (0.70, 0.80), "spiral": (0.75, 0.85)}


def bar_rows(shape, layout, count, h, cover):
    """Distance from the compressed edge and number of bars of each row."""
    if shape == "circular":
        r = h / 2.0
        return [(r - (r - cover) * math.cos(2.0 * math.pi * (i + 0.5) / count), 1.0) for i in range(count)]
    if layout == "two_faces":
        return [(cover, count / 2.0), (h - cover, count / 2.0)]
    k = count // 4
    step = (h - 2.0 * cover) / k
    return [(cover + i * step, k + 1.0 if i in (0, k) else 2.0) for i in range(k + 1)]


def pressed(shape, a, b, h):
    """Area of the compressed zone of depth a and the distance of its centroid from the middle of the section."""
    a = min(a, h)
    if shape == "rectangular":
        return a * b, (h - a) / 2.0
    r = h / 2.0
    half = math.acos(max(min(1.0 - a / r, 1.0), -1.0))
    area = r**2 * (half - math.sin(half) * math.cos(half))
    return area, 0.0 if area <= 0.0 else 2.0 * r**3 * math.sin(half) ** 3 / (3.0 * area)


def _formula(v, ctx):
    f, fy, h, cover = v["concrete_strength"], v["yield_strength"], v["height"], v["bar_edge"]
    check_range("aci318_95", f, fy, CALC_ID)
    shape, count = v["shape"], round(v["bars"])
    gross, _ = column_shape(v, CALC_ID)
    b = v["width"]
    if 2.0 * cover >= (h if b is None else min(b, h)):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: bar_edge leaves no room for the bars.",
            hint="It is the distance from the face to the centre of the bars, in mm.",
        )
    layout = v["layout"]
    if shape == "rectangular" and (count % 2 if layout == "two_faces" else count % 4):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: two_faces needs an even number of bars, all_sides a multiple of 4.",
            hint="With all_sides each face has the same number of bars, corners included.",
        )
    if count < (6 if v["ties"] == "spiral" else 4):
        ctx.warn("too_few_bars", "A column needs at least 4 bars inside ties and 6 inside a spiral (10.9.2).")
    rows = [(y, n * v["bar_area"]) for y, n in bar_rows(shape, layout, count, h, cover)]
    steel = sum(area for _, area in rows)
    share = 100.0 * steel / gross
    if not 1.0 - 1e-9 <= share <= 8.0 * (1.0 + 1e-9):
        ctx.warn("steel_ratio", "The bars must be 1 to 8 % of the section (10.9.1).")
    beta = aci_beta(f)

    def strength(x):
        a = min(beta * x, h)
        zone, arm = pressed(shape, a, b, h)
        force = 0.85 * f * zone
        moment = force * arm
        for y, area in rows:
            stress = max(min(E_STEEL * 0.003 * (x - y) / x, fy), -fy)
            if y < a:
                stress -= 0.85 * f
            force += stress * area
            moment += stress * area * (h / 2.0 - y)
        return force, moment

    small, top = KINDS[v["ties"]]
    crushed = 0.85 * f * (gross - steel) + fy * steel
    largest = small * top * crushed
    x_balanced = balanced(fy) * max(y for y, _ in rows)
    at_balance, moment_balance = strength(x_balanced)
    start = 0.10 * f * gross
    if fy > GRADE_60 + 0.7 or (h - 2.0 * cover) / h < 0.70 * (1.0 - 1e-9):
        start = min(start, small * max(at_balance, 0.0))
    force = v["axial_force"] * 1000.0
    phi = small if force >= start > 0.0 else 0.90 - (0.90 - small) * (force / start if start > 0.0 else 0.0)
    result = {
        "largest_force": largest / 1000.0,
        "axial_use": 100.0 * force / largest,
        "reduction_factor": phi,
        "steel_share": share,
        "balanced_force": small * at_balance / 1000.0,
        "balanced_moment": small * moment_balance / 1e6,
        "axial_strength_nominal": crushed / 1000.0,
    }
    if force > largest * (1.0 + 1e-9):
        ctx.warn("force_too_high", "The axial force is above the largest one that the code allows.")
        result["utilization"] = 100.0 * force / largest
        return result
    low, high = 1e-3 * h, 20.0 * h
    for _ in range(200):
        x = (low + high) / 2.0
        if strength(x)[0] < force / phi:
            low = x
        else:
            high = x
    moment = phi * strength(x)[1]
    use = max(100.0 * v["moment"] * 1e6 / moment, 100.0 * force / largest)
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("moment_too_high", f"The moment uses {100.0 * v['moment'] * 1e6 / moment:.4g} % of the design moment.")
    return result | {"utilization": use, "moment_strength": moment / 1e6, "neutral_axis": x}


register(
    Calculation(
        id=CALC_ID,
        name="Axial force and moment strength of a column (ACI 318-95)",
        version="1.0.0",
        summary="Design strength of a rectangular or round column under axial force and bending by strain compatibility, with the balanced point and the largest axial force, to ACI 318-95, 9.3 and 10.3.",
        keywords=(
            "column",
            "interaction diagram",
            "axial load and bending",
            "balanced point",
            "tied column",
            "spiral column",
            "strength reduction factor",
            "ACI 318",
            "柱压弯",
            "P-M曲线",
            "相关曲线",
            "美标柱",
            "螺旋箍筋柱",
            "圆柱偏心受压",
            "平衡破坏",
        ),
        inputs=(
            *COLUMN_SHAPE,
            positive("bar_edge", "From the face of the column to the centre of the bars.", "mm", "d_1"),
            Param("bars", "Number of all long bars.", whole=True, unit="1", symbol="n", hard_min=4.0, hard_max=200.0),
            positive("bar_area", "Area of one bar.", "mm**2", "A_b"),
            Param(
                "layout",
                "Rectangular: bars at the two faces across the bending, or the same number at each of the four faces.",
                kind="choice",
                choices=("two_faces", "all_sides"),
                default="all_sides",
                default_reason="usual in columns",
            ),
            FC,
            FY,
            Param(
                "ties",
                "Ties, or a spiral that meets 10.9.3.",
                kind="choice",
                choices=("ties", "spiral"),
                default="ties",
                default_reason="usual in rectangular columns",
            ),
            not_negative("axial_force", "Factored axial compression.", "kN", "P_u"),
            zero(
                "moment", "Factored moment, with the effect of slenderness (R-4602).", "kN*m", "M_u", "axial force only"
            ),
        ),
        outputs=(
            Output(
                "utilization",
                "The larger one of moment over design moment and force over largest force.",
                "percent",
                "η",
            ),
            Output("moment_strength", "Design moment together with this axial force.", "kN*m", "φM_n"),
            Output("largest_force", "Largest design axial force.", "kN", "φP_max"),
            Output("axial_use", "Axial force over the largest one.", "percent", "η_P"),
            Output("reduction_factor", "Strength reduction factor for this axial force.", "1", "φ"),
            Output("neutral_axis", "Depth of the neutral axis.", "mm", "c"),
            Output("balanced_force", "Design axial force at the balanced point.", "kN", "φP_b"),
            Output("balanced_moment", "Design moment at the balanced point.", "kN*m", "φM_b"),
            Output("steel_share", "Long bars over the area of the column.", "percent", "ρ_g"),
            Output("axial_strength_nominal", "Nominal strength without moment.", "kN", "P_o"),
        ),
        formulas=(
            "P_n = 0.85·f_ck·A_c + Σσ_s·A_b, M_n = 0.85·f_ck·A_c·y_c + Σσ_s·A_b·(h/2 − y)",
            "σ_s = 29000000·0.003·(c − y)/c in psi, between −f_yk and f_yk",
            "A_c is the part of the section with the depth β_1·c, less the bars in it",
            "β_1 = 0.85 − 0.05·(f_ck − 4000)/1000, 0.65 to 0.85, f_ck in psi",
            "φP_max = 0.80·0.70·P_o with ties, 0.85·0.75·P_o with a spiral",
            "P_o = 0.85·f_ck·(A_g − A_st) + f_yk·A_st",
            "φ = 0.70 or 0.75, in line up to 0.90 for P_u from 0.10·f_ck·A_g down to 0",
            "that limit is φP_b if this is smaller and the steel is above 60000 psi or (h − 2·d_1)/h < 0.70",
            "balanced point: c = 87000/(87000 + f_yk)·d, f_yk in psi",
        ),
        assumptions=(
            "Plane sections stay plane. Concrete crushes at a strain of 0.003 and carries no tension.",
            "Bars are the same size. In a round column no bar lies on the axis of the bending.",
        ),
        limitations=(
            SCOPE_CODES,
            "For bending about one axis. For an axial tension force use a different calculation.",
            "A least moment is not needed, because the factors 0.80 and 0.85 cover small eccentricities.",
        ),
        sources=(
            aci318("9.3.2.2", "Strength reduction factor."),
            aci318("10.2", "Strains and stress block."),
            aci318("10.3.5", "Largest axial force."),
            aci318("10.9", "Limits of the bars."),
        ),
        related=(
            "mechanical/R-4602",
            "mechanical/R-4603",
            "mechanical/R-4506",
            "mechanical/R-4703",
        ),
        formula=_formula,
    )
)
