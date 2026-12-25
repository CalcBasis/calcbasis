"""mechanical/G-6004 — GB 50017 shear strength of the column panel zone at a rigid beam-to-column joint."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-6004"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="12.3.3, expressions (12.3.3-3) to (12.3.3-6)",
    note="Panel zone with transverse stiffeners at the beam flanges: (M_b1 + M_b2)/V_p ≤ f_ps, with the "
    "panel volume V_p = h_b1·h_c1·t_w for H columns, 1.8·h_b1·h_c1·t_w for box columns and "
    "(π/2)·h_b1·d_c·t_c for circular tubes. f_ps = 4/3·f_v for λ_n,s ≤ 0.6, (7 − 5·λ_n,s)/3·f_v for "
    "0.6 < λ_n,s ≤ 0.8, and [1 − 0.75·(λ_n,s − 0.8)]·f_v for 0.8 < λ_n,s ≤ 1.2. With N/(A·f) above 0.4 and "
    "λ_n,s ≤ 0.8, f_ps is multiplied by √(1 − (N/(A·f))²). λ_n,s should not exceed 0.8, or 1.2 for "
    "single-storey and low-rise light buildings. The normalised slenderness λ_n,s is an input here, "
    "because one of its two expressions is not legible in the public copy consulted. Method cited; text not "
    "reproduced. Checked against a public online copy of the text of GB 50017-2017 on 2026-12-19.",
)

VOLUME = {"h_section": 1.0, "box": 1.8, "circular_tube": math.pi / 2.0}
LIMITS = {"ordinary": 0.8, "light_low_rise": 1.2}


def strength_factor(slenderness: float) -> float:
    """f_ps/f_v for λ_n,s up to 1.2."""
    if slenderness <= 0.6:
        return 4.0 / 3.0
    if slenderness <= 0.8:
        return (7.0 - 5.0 * slenderness) / 3.0
    return 1.0 - 0.75 * (slenderness - 0.8)


def _formula(v, ctx):
    lam = v["slenderness"]
    if lam > 1.2:
        raise CalcError(
            "out_of_scope",
            f"λ_n,s = {lam:g} is above 1.2, the end of the range for which the standard gives f_ps.",
            hint="Thicken the panel zone or add a doubler plate or diagonal stiffeners.",
        )
    factor = strength_factor(lam)
    n = v["axial_ratio"]
    correction = 1.0
    if n > 0.4:
        if lam > 0.8:
            raise CalcError(
                "out_of_scope",
                "The standard gives the axial force correction only for λ_n,s up to 0.8.",
                hint="Reduce λ_n,s to 0.8 or less by thickening the panel zone.",
            )
        if n >= 1.0:
            raise CalcError(
                "out_of_scope",
                "With an axial force ratio of 1 the correction √(1 − n²) leaves the panel zone no shear strength.",
                hint="The column is fully used by its axial force; use a larger column.",
            )
        correction = math.sqrt(1.0 - n**2)
    volume = VOLUME[v["column_type"]] * v["beam_depth"] * v["panel_width"] * v["thickness"]
    stress = abs(v["moment_1"] + v["moment_2"]) * 1e6 / volume
    strength = factor * correction * v["shear_strength"]
    limit = LIMITS[v["building"]]
    out = {
        "panel_stress": stress,
        "panel_strength": strength,
        "utilisation": stress / strength,
        "panel_volume": volume,
        "strength_factor": factor,
        "axial_correction": correction,
        "slenderness_limit": limit,
    }
    if lam > limit:
        ctx.warn("slenderness_limit_exceeded", f"λ_n,s exceeds the limit of {limit:g} for this kind of building.")
    if out["utilisation"] > 1.0:
        ctx.warn(
            "check_fails", "The panel zone is overstressed: thicken it, add a doubler plate or diagonal stiffeners."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Panel zone shear at rigid beam-to-column joints (GB 50017)",
        version="1.0.1",
        summary=(
            "Shear check of the column panel zone of a rigid beam-to-column joint with transverse stiffeners "
            "per GB 50017 clause 12.3.3: panel volume for H, box and circular tube columns, shear strength "
            "from the normalised slenderness, and the correction for high axial force."
        ),
        keywords=(
            "GB 50017 panel zone shear",
            "beam-column joint panel zone strength",
            "column web panel doubler plate check",
            "panel zone volume box column tube",
            "节点域受剪承载力",
            "节点域 抗剪强度",
            "梁柱刚接 节点域",
            "节点域 正则化宽厚比",
        ),
        inputs=(
            Param("column_type", "Section of the column.", kind="choice", choices=tuple(VOLUME)),
            Param("moment_1", "Design end moment of the beam on one side of the panel.", unit="kN*m", symbol="M_b1"),
            Param(
                "moment_2",
                "Design end moment of the beam on the other side, with the sign that adds to the panel shear.",
                unit="kN*m",
                symbol="M_b2",
                default=0.0,
                default_reason="A joint with a beam on one side only.",
            ),
            Param(
                "beam_depth", "Distance between the centre lines of the beam flanges.", unit="mm", symbol="h_b1", **_POS
            ),
            Param(
                "panel_width",
                "Distance between the centre lines of the column flanges; for a circular tube, the diameter "
                "to the centre line of the wall.",
                unit="mm",
                symbol="h_c1",
                **_POS,
            ),
            Param(
                "thickness",
                "Thickness of the column web in the panel, or of the tube wall.",
                unit="mm",
                symbol="t_w",
                **_POS,
            ),
            Param("shear_strength", "Design shear strength of the panel steel.", unit="MPa", symbol="f_v", **_POS),
            Param(
                "slenderness",
                "Normalised shear slenderness of the panel zone, from clause 12.3.3.",
                symbol="λ_n,s",
                **_POS,
            ),
            Param(
                "axial_ratio",
                "Axial force ratio of the column, N/(A·f).",
                symbol="n",
                default=0.0,
                default_reason="No axial force correction unless the ratio is given.",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "building",
                "Ordinary building, or single-storey or low-rise light building.",
                kind="choice",
                choices=tuple(LIMITS),
                default="ordinary",
                default_reason="The stricter limit on λ_n,s applies unless the building is light and low.",
            ),
        ),
        outputs=(
            Output("utilisation", "Panel stress divided by its strength.", "1", "τ_p/f_ps"),
            Output("panel_stress", "Shear stress in the panel, (M_b1 + M_b2)/V_p.", "MPa", "τ_p"),
            Output("panel_strength", "Shear strength of the panel zone.", "MPa", "f_ps"),
            Output("slenderness_limit", "Limit on λ_n,s.", "1", "[λ_n,s]"),
            Output("panel_volume", "Volume of the panel zone.", "mm**3", "V_p", intermediate=True),
            Output("strength_factor", "f_ps/f_v before the axial correction.", "1", "k_ps", intermediate=True),
            Output("axial_correction", "Correction for axial force.", "1", "k_N", intermediate=True),
        ),
        formulas=(
            "(M_b1 + M_b2)/V_p ≤ f_ps",
            "V_p = h_b1·h_c1·t_w (H), 1.8·h_b1·h_c1·t_w (box), (π/2)·h_b1·d_c·t_c (tube)",
            "λ_n,s ≤ 0.6: f_ps = 4/3·f_v",
            "0.6 < λ_n,s ≤ 0.8: f_ps = (7 − 5·λ_n,s)/3·f_v",
            "0.8 < λ_n,s ≤ 1.2: f_ps = [1 − 0.75·(λ_n,s − 0.8)]·f_v",
            "n > 0.4, λ_n,s ≤ 0.8: f_ps·√(1 − n²)",
        ),
        assumptions=("Transverse stiffeners at least as thick as the beam flanges are fitted at both beam flanges.",),
        limitations=(
            "λ_n,s must be worked out from clause 12.3.3 and entered; it is not calculated here.",
            "With an axial force ratio above 0.4 and λ_n,s above 0.8 the calculation is refused, because the "
            "standard gives no correction for that case.",
            "Seismic design has further panel zone requirements in chapter 17 and GB 50011.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-6005", "mechanical/G-5105", "mechanical/G-6506"),
        formula=_formula,
    )
)
