"""mechanical/L-6301 — seismic force on nonstructural components, ASCE 7-02 9.6.1.3."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-6301"


def _formula(v, ctx):
    warn_edition(ctx)
    rp = v["response_factor"]
    if v["shallow_anchors"] == "yes" and rp > 1.5:
        rp = 1.5
        ctx.warn("shallow_anchors", "Shallow anchors: R_p = 1.5 for the force in the connected part.")
    ratio = min(v["attachment_height"] / v["roof_height"], 1.0)
    sds, ip, w = v["s_ds"], v["importance_factor"], v["weight"]
    raw = 0.4 * v["amplification"] * sds * w / (rp / ip) * (1.0 + 2.0 * ratio)
    low, high = 0.3 * sds * ip * w, 1.6 * sds * ip * w
    force = min(max(raw, low), high)
    if raw < low:
        ctx.warn("lower_limit", "The lower limit 0.3 S_DS I_p W_p governs.")
    elif raw > high:
        ctx.warn("upper_limit", "The upper limit 1.6 S_DS I_p W_p governs.")
    return {
        "design_force": force,
        "force_coefficient": force / w,
        "calculated_force": raw,
        "lower_limit": low,
        "upper_limit": high,
        "vertical_force": 0.2 * sds * w,
        "height_ratio": ratio,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Seismic force on equipment and nonstructural components (ASCE 7-02)",
        version="1.0.0",
        summary="Horizontal seismic design force F_p of equipment, pipes and other nonstructural components to ASCE 7-02, with its upper and lower limits and the vertical seismic force.",
        keywords=(
            "ASCE 7-02",
            "nonstructural component seismic force",
            "Fp",
            "equipment anchorage seismic",
            "component amplification factor ap",
            "1.6 SDS Ip Wp",
            "0.3 SDS Ip Wp",
            "美标地震",
            "非结构构件地震力",
            "设备抗震锚固",
        ),
        inputs=(
            Param(
                "weight",
                "Operating weight of the component.",
                unit="kN",
                symbol="W_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "s_ds",
                "Design spectral acceleration at short periods, in g (mechanical/L-6004).",
                symbol="S_DS",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "amplification",
                "Component amplification factor, from Table 9.6.2.2 or 9.6.3.2.",
                symbol="a_p",
                hard_min=1.0,
                hard_max=2.5,
            ),
            Param(
                "response_factor",
                "Component response modification factor, from Table 9.6.2.2 or 9.6.3.2.",
                symbol="R_p",
                hard_min=1.0,
                hard_max=5.0,
            ),
            Param(
                "importance_factor",
                "Component importance factor: 1.5 for life safety, hazardous content, public storage racks or continued operation of essential facilities, otherwise 1.0.",
                symbol="I_p",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "attachment_height",
                "Height of the attachment above the base; 0 at or below the base.",
                unit="m",
                symbol="z",
                hard_min=0.0,
            ),
            Param(
                "roof_height",
                "Average roof height above the base.",
                unit="m",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shallow_anchors",
                "Shallow expansion, chemical or cast-in anchors.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="Ductile or deep anchorage.",
            ),
        ),
        outputs=(
            Output("design_force", "Horizontal seismic design force at the centre of gravity.", "kN", "F_p"),
            Output("force_coefficient", "Design force over weight.", "1", "F_p/W_p"),
            Output("calculated_force", "Force before the limits.", "kN", "F_p0"),
            Output("lower_limit", "Lower limit.", "kN", "F_p,min"),
            Output("upper_limit", "Upper limit.", "kN", "F_p,max"),
            Output("vertical_force", "Vertical seismic force, up or down.", "kN", "F_pv"),
            Output("height_ratio", "Height ratio, not more than 1.", "1", "z/h"),
        ),
        formulas=(
            "F_p = 0.4 a_p S_DS W_p/(R_p/I_p) (1 + 2 z/h)",
            "0.3 S_DS I_p W_p ≤ F_p ≤ 1.6 S_DS I_p W_p",
            "F_pv = ±0.2 S_DS W_p, with ρ = 1",
        ),
        assumptions=("The force acts in each horizontal direction separately, spread like the mass of the component.",),
        limitations=(
            "The tables of a_p and R_p are not included.",
            "Forces in the anchors themselves have further rules (9.6.1.6).",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "9.6.1.3, 9.6.1.5, 9.6.1.6.1, 9.5.2.7, Eq. 9.6.1.3-1 to -3",
                "Component force, limits, importance factor and the rule for shallow anchors.",
            ),
        ),
        related=(
            "mechanical/L-6004",
            "mechanical/L-8201",
        ),
        formula=_formula,
    )
)
