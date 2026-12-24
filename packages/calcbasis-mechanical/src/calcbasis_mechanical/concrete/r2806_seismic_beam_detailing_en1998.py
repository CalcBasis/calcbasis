"""mechanical/R-2806 — Seismic beam: bars and hoops of the end zones (EN 1998-1)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._abroad import (
    ALPHA_CC,
    BAR_STRENGTH,
    CYLINDER,
    DUCTILITY,
    ES,
    SAFETY,
    check_range,
    curvature_ductility,
    en1998_1,
    en_mean_tension,
)

CALC_ID = "mechanical/R-2806"


def _formula(v, ctx):
    f, fy, b, d, h = v["concrete_strength"], v["yield_strength"], v["width"], v["effective_depth"], v["height"]
    check_range("en1992", f, fy, CALC_ID)
    if d >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="It ends at the centre of the tension bars.",
        )
    high = v["ductility_class"] == "high"
    ductility = curvature_ductility(v, CALC_ID)
    steel = fy / 1.15
    pulled, pressed = v["tension_steel"] / (b * d), v["compression_steel"] / (b * d)
    most = pressed + 0.0018 / (ductility * steel / ES) * v["long_term_factor"] * f / v["concrete_factor"] / steel
    least = 0.5 * en_mean_tension(f) / fy
    half = 0.5 * v["tension_steel"] + v["needed_compression"]
    thin, tie = v["bar_diameter"], v["hoop_diameter"]
    if high:
        spacing, zone = min(h / 4.0, 24.0 * tie, 175.0, 6.0 * thin), 1.5 * h
    else:
        spacing, zone = min(h / 4.0, 24.0 * tie, 225.0, 8.0 * thin), h
    result = {
        "ductility_factor": ductility,
        "tension_ratio": 100.0 * pulled,
        "compression_ratio": 100.0 * pressed,
        "largest_ratio": 100.0 * most,
        "smallest_ratio": 100.0 * least,
        "largest_steel": most * b * d,
        "smallest_steel": least * b * d,
        "least_compression_steel": half,
        "critical_length": zone,
        "hoop_spacing": spacing,
        "utilization": 100.0 * pulled / most,
    }
    if pulled > most * (1.0 + 1e-9):
        ctx.warn(
            "too_much_steel",
            "The tension steel is above the limit, so the beam is not ductile enough. Add compression steel or make the beam deeper.",
        )
    if pulled < least * (1.0 - 1e-9):
        ctx.warn("too_little_steel", "The tension steel is below the smallest amount.")
    if v["compression_steel"] < half * (1.0 - 1e-9):
        ctx.warn(
            "compression_steel_too_small",
            "The pressed side needs at least half of the tension steel, on top of what the strength needs there.",
        )
    if tie < 6.0 * (1.0 - 1e-9):
        ctx.warn("hoops_too_thin", "The hoops must be at least 6 mm thick.")
    if v["chosen_spacing"] is not None and v["chosen_spacing"] > spacing * (1.0 + 1e-9):
        ctx.warn("hoops_too_far_apart", "The spacing of your hoops is above the largest one.")
    if high and thin < 14.0 * (1.0 - 1e-9):
        ctx.warn(
            "bars_too_thin",
            "High ductility needs two bars of at least 14 mm at the top and at the bottom along the whole beam.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Seismic beam: bars and hoops of the end zones (EN 1998-1)",
        version="1.0.0",
        summary="Largest and smallest steel, end zones and hoop spacing of a beam in a building of medium or high ductility, to EN 1998-1, 5.4.3.1 and 5.5.3.1.",
        keywords=(
            "tension steel ratio",
            "ductile beam",
            "Eurocode 8 beam ends",
            "local ductility",
            "critical region",
            "seismic beam",
            "hoop spacing",
            "maximum reinforcement ratio",
            "DCM",
            "DCH",
            "EN 1998",
            "Eurocode 8",
            "欧标抗震梁",
            "梁端加密区",
            "最大配筋率",
            "局部延性",
        ),
        inputs=(
            Param(
                "ductility_class",
                "Ductility class of the building: medium (DCM) or high (DCH).",
                kind="choice",
                choices=("medium", "high"),
            ),
            positive("width", "Width of the pressed side of the beam. All steel ratios use this width.", "mm", "b"),
            positive("height", "Height of the beam.", "mm", "h_w"),
            positive("effective_depth", "Depth from the pressed edge to the centre of the tension bars.", "mm", "d"),
            positive(
                "tension_steel",
                "Steel on the pulled side at the end of the beam, with slab bars inside the effective width.",
                "mm**2",
                "A_s",
            ),
            positive("compression_steel", "Steel on the pressed side.", "mm**2", "A_s2"),
            zero(
                "needed_compression",
                "Compression steel that the strength of the section needs.",
                "mm**2",
                "A_n",
                "the concrete alone carries the pressure",
            ),
            positive("bar_diameter", "Diameter of the thinnest long bar.", "mm", "d_bL"),
            positive("hoop_diameter", "Diameter of the hoops.", "mm", "d_bw"),
            *DUCTILITY,
            CYLINDER,
            BAR_STRENGTH,
            positive("chosen_spacing", "Spacing of your hoops, to check it.", "mm", "s", False),
            ALPHA_CC,
            SAFETY,
        ),
        outputs=(
            Output("ductility_factor", "Curvature ductility that the end zone needs.", "1", "μ_φ"),
            Output("tension_ratio", "Ratio of the tension steel.", "percent", "ρ"),
            Output("compression_ratio", "Ratio of the compression steel.", "percent", "ρ_2"),
            Output("largest_ratio", "Largest ratio of the tension steel in the end zones.", "percent", "ρ_max"),
            Output("smallest_ratio", "Smallest ratio of the tension steel along the whole beam.", "percent", "ρ_min"),
            Output("largest_steel", "Largest tension steel.", "mm**2", "A_max"),
            Output("smallest_steel", "Smallest tension steel.", "mm**2", "A_min"),
            Output(
                "least_compression_steel", "Smallest steel on the pressed side in the end zones.", "mm**2", "A_half"
            ),
            Output("critical_length", "Length of the end zone.", "mm", "l_cr"),
            Output("hoop_spacing", "Largest spacing of the hoops in the end zone.", "mm", "s_max"),
            Output("utilization", "Tension steel over the largest one.", "percent", "η"),
        ),
        formulas=(
            "ρ = A_s/(b·d), ρ_2 = A_s2/(b·d)",
            "ρ_max = ρ_2 + 0.0018·f_cd/(μ_φ·ε_syd·f_yd), A_max = ρ_max·b·d, η = ρ/ρ_max",
            "μ_φ = 2·q_o − 1 for T_1 ≥ T_C; μ_φ = 1 + 2·(q_o − 1)·T_C/T_1 below; 1.5 times for bars of class B",
            "ε_syd = f_yd/E_s, f_yd = f_yk/1.15, E_s = 200000 MPa, f_cd = α_cc·f_ck/γ_c",
            "ρ_min = 0.5·f_ctm/f_yk, A_min = ρ_min·b·d",
            "A_half = 0.5·A_s + A_n",
            "l_cr = h_w for DCM, 1.5·h_w for DCH",
            "s_max = min(h_w/4, 24·d_bw, 225 mm, 8·d_bL) for DCM; s_max = min(h_w/4, 24·d_bw, 175 mm, 6·d_bL) for DCH",
        ),
        assumptions=("One direction of the moment is checked. Check the end again with top and bottom changed.",),
        limitations=(
            "Uses the values that EN 1998-1 recommends. A National Annex may change them.",
            "The first hoop is at most 50 mm from the face of the column.",
            "A column that stands on the beam and ends there needs end zones of 2·h_w on both sides.",
            "High ductility also needs one quarter of the largest top steel at the supports along the whole beam.",
            "The strength in bending and shear is not checked, see mechanical/R-2501 and mechanical/R-2805.",
        ),
        sources=(
            en1998_1("5.4.3.1.2", "Beams of medium ductility."),
            en1998_1("5.5.3.1.3", "Beams of high ductility."),
            en1998_1("5.2.3.4", "Curvature ductility."),
        ),
        related=(
            "mechanical/R-2805",
            "mechanical/R-4509",
            "mechanical/R-2801",
        ),
        formula=_formula,
    )
)
