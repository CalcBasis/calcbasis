"""mechanical/R-7306 — Beam or slab with unbonded tendons (ACI 318-95)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._aci import (
    BENDING,
    FC,
    GRADE_60,
    INCH,
    PSI,
    SCOPE_CODES,
    aci318,
    aci_beta,
    check_depth,
    check_range,
)

CALC_ID = "mechanical/R-7306"


def _formula(v, ctx):
    f, b, h, dp = v["concrete_strength"], v["width"], v["height"], v["tendon_depth"]
    check_range("aci318_95", f, None, CALC_ID)
    if dp >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: tendon_depth must be below height.",
            hint="It ends at the centre of the tendons.",
        )
    ultimate, elastic, lasting, fy = v["tendon_strength"], v["tendon_yield"], v["effective_stress"], v["yield_strength"]
    if not lasting < elastic <= ultimate:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the stresses must rise from effective_stress over tendon_yield to tendon_strength.",
            hint="Check the three stresses.",
        )
    if lasting < 0.5 * ultimate * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the formulas need an effective stress of at least half of the strength (18.7.2).",
            hint="Find the tendon stress from strains instead.",
        )
    tendons, span = v["tendon_area"], v["span"] * 1000.0
    slender = span / h
    ratio = tendons / (b * dp)
    part, cap = (100.0, 60000.0) if slender <= 35.0 * (1.0 + 1e-9) else (300.0, 30000.0)
    stress = min(lasting + 10000.0 * PSI + f / (part * ratio), elastic, lasting + cap * PSI)
    bars, d = v["steel_area"], v["effective_depth"]
    if bars > 0.0 and d is None:
        raise CalcError(
            "missing_input", f"{CALC_ID}: steel_area needs effective_depth.", hint="Give the depth of the bars."
        )
    if d is not None:
        check_depth(d, h, CALC_ID)
    first, second = tendons * stress, bars * fy
    block = (first + second) / (0.85 * f * b)
    if block >= dp:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the pressed zone reaches the tendons.",
            hint="Use less steel or a thicker section.",
        )
    index = (first + second) / (b * dp * f)
    limit = 0.36 * aci_beta(f)
    if index > limit * (1.0 + 1e-9):
        ctx.warn(
            "too_much_steel",
            "The steel index is above 0.36·β_1. The strength must then be found from the concrete (18.8.2).",
        )
    moment = first * (dp - block / 2.0) + (second * (d - block / 2.0) if bars > 0.0 else 0.0)
    strength = BENDING * moment / 1e6
    force = tendons * lasting
    mean, section, out = force / (b * h), b * h**2 / 6.0, dp - h / 2.0
    crack = section * (7.5 * math.sqrt(f / PSI) * PSI + mean + force * out / section) / 1e6
    needed = v["moment"]
    if needed > strength * (1.0 + 1e-9):
        ctx.warn("bending_too_high", f"The moment uses {100.0 * needed / strength:.4g} % of the design strength.")
    if strength < 1.2 * crack * (1.0 - 1e-9) and strength < 2.0 * needed * (1.0 - 1e-9):
        ctx.warn(
            "cracks_and_fails", "The strength is below 1.2 times the cracking moment (18.8.3). Add bars or tendons."
        )
    result = {
        "utilization": 100.0 * needed / strength,
        "moment_strength": strength,
        "tendon_stress": stress,
        "slenderness": slender,
        "block_depth": block,
        "steel_index": index,
        "index_limit": limit,
        "mean_prestress": mean,
        "cracking_moment": crack,
    }
    grip = min(fy, GRADE_60)
    if v["member"] == "beam_or_one_way_slab":
        for name in ("place", "service_moment"):
            if v[name] is not None:
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: {name} belongs to flat plates.",
                    hint="Leave it out, or choose member flat_plate.",
                )
        least = 0.004 * b * h / 2.0
    else:
        if v["place"] is None:
            raise CalcError("missing_input", f"{CALC_ID}: a flat plate needs place.", hint="Choose span or column.")
        result |= {"tendon_spacing": min(8.0 * h, 60.0 * INCH), "least_prestress": 125.0 * PSI}
        if mean < 125.0 * PSI * (1.0 - 1e-9):
            ctx.warn("prestress_too_low", "The mean prestress is below 125 psi, 0.862 MPa (18.12.4).")
        if v["place"] == "column":
            if v["service_moment"] is not None:
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: service_moment is only used in the span.",
                    hint="Leave it out at a column.",
                )
            least = 0.00075 * h * span
        else:
            if v["service_moment"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: a flat plate in the span needs service_moment.",
                    hint="Give the moment without load factors.",
                )
            bend = (v["service_moment"] * 1e6 - force * out) / section
            pull, press = bend - mean, bend + mean
            result["tension_stress"] = pull
            least = 0.0
            if pull > 2.0 * math.sqrt(f / PSI) * PSI * (1.0 + 1e-9):
                result["tension_force"] = pull * h * pull / (pull + press) / 2.0 * b / 1000.0
                least = result["tension_force"] * 1000.0 / (0.5 * grip)
    result["least_bars"] = least
    if v["place"] != "column" and bars < least * (1.0 - 1e-9):
        ctx.warn("too_few_bars", f"The section needs at least {least:.4g} mm2 of bonded bars (18.9).")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Beam or slab with unbonded tendons (ACI 318-95)",
        version="1.0.0",
        summary="Stress in unbonded tendons at bending failure, moment strength, mean prestress and the least bonded bars of a rectangular beam, one-way slab or flat plate, to ACI 318-95, 18.7 to 18.9 and 18.12.",
        keywords=(
            "unbonded tendons",
            "post-tensioned slab",
            "flat plate",
            "minimum bonded reinforcement",
            "tendon stress",
            "tendon spacing",
            "ACI 318",
            "无粘结预应力",
            "后张板",
            "无梁板",
            "无粘结筋应力",
            "最小非预应力筋",
            "美标预应力板",
        ),
        inputs=(
            Param(
                "member",
                "beam_or_one_way_slab: beam or slab that spans one way. flat_plate: two-way slab of constant thickness.",
                kind="choice",
                choices=("beam_or_one_way_slab", "flat_plate"),
            ),
            Param(
                "place",
                "Flat plate: span (positive moment) or column (negative moment).",
                kind="choice",
                choices=("span", "column"),
                required=False,
            ),
            positive("width", "Width of the beam or of the strip of slab.", "mm", "b"),
            positive("height", "Overall depth.", "mm", "h"),
            positive("span", "Span in the direction of the tendons.", "m", "l"),
            positive("tendon_area", "Area of the tendons in this width.", "mm**2", "A_ps"),
            positive("tendon_depth", "Depth from the pressed edge to the centre of the tendons.", "mm", "d_p"),
            positive("tendon_strength", "Specified tensile strength of the tendons.", "MPa", "f_pu"),
            positive("tendon_yield", "Specified yield strength of the tendons.", "MPa", "f_py"),
            positive("effective_stress", "Stress in the tendons after all losses.", "MPa", "f_se"),
            FC,
            not_negative(
                "moment", "Factored moment on this width, with the moments from the held prestress.", "kN*m", "M_u"
            ),
            zero("steel_area", "Bonded bars on the pulled side.", "mm**2", "A_s", "no bonded bars"),
            positive("effective_depth", "Depth of the bonded bars.", "mm", "d", False),
            Param(
                "yield_strength",
                "Specified yield strength of the bonded bars.",
                unit="MPa",
                symbol="f_yk",
                default=413.7,
                default_reason="Grade 60",
                hard_min=200.0,
                hard_max=552.0,
            ),
            positive("service_moment", "Flat plate in the span: moment without load factors.", "kN*m", "M_s", False),
        ),
        outputs=(
            Output("utilization", "Factored moment over design strength.", "percent", "η"),
            Output("moment_strength", "Design moment strength.", "kN*m", "φM_n"),
            Output("tendon_stress", "Stress in the tendons at failure.", "MPa", "f_ps"),
            Output("slenderness", "Span over depth.", "1", "λ"),
            Output("block_depth", "Depth of the stress block.", "mm", "a"),
            Output("steel_index", "Steel index.", "1", "ω"),
            Output("index_limit", "Limit of the steel index.", "1", "ω_max"),
            Output("mean_prestress", "Mean prestress after all losses.", "MPa", "f_pc"),
            Output("cracking_moment", "Moment at which the section cracks.", "kN*m", "M_cr"),
            Output(
                "least_bars",
                "Least bonded bars in this width. At a column: for the whole panel, close to the column.",
                "mm**2",
                "A_min",
            ),
            Output("tendon_spacing", "Flat plate: largest spacing of the tendons.", "mm", "s_max"),
            Output("least_prestress", "Flat plate: least mean prestress.", "MPa", "f_p1"),
            Output(
                "tension_stress",
                "Flat plate in the span: edge stress without load factors, pull positive.",
                "MPa",
                "f_t",
            ),
            Output("tension_force", "Pull in the concrete, if f_t is above 2·√f_ck in psi.", "kN", "N_c"),
        ),
        formulas=(
            "λ = l/h ≤ 35: f_ps = f_se + 10000 + f_ck/(100·ρ_p) ≤ f_se + 60000, in psi",
            "λ > 35: f_ps = f_se + 10000 + f_ck/(300·ρ_p) ≤ f_se + 30000, in psi",
            "f_ps ≤ f_py, ρ_p = A_ps/(b·d_p)",
            "a = (A_ps·f_ps + A_s·f_yk)/(0.85·f_ck·b)",
            "φM_n = 0.90·[A_ps·f_ps·(d_p − a/2) + A_s·f_yk·(d − a/2)]",
            "ω = (A_ps·f_ps + A_s·f_yk)/(b·d_p·f_ck) ≤ 0.36·β_1",
            "M_cr = b·h²/6·(7.5·√f_ck + f_pc) + A_ps·f_se·(d_p − h/2), φM_n ≥ 1.2·M_cr",
            "beam or one-way slab: A_min = 0.004·b·h/2",
            "flat plate, span: A_min = N_c/(0.5·f_yk) for f_t > 2·√f_ck in psi, N_c = f_t²·h·b/[2·(f_t + f_c)]",
            "f_t and f_c are the edge stresses from M_s and the prestress",
            "flat plate, column: A_min = 0.00075·h·l",
            "s_max = min(8·h, 5 ft), f_pc ≥ 125 psi",
        ),
        assumptions=(
            "The section is a rectangle. Its area is not reduced for the ducts.",
            "The bonded bars yield.",
        ),
        limitations=(
            SCOPE_CODES,
            "The bars at a column lie within 1.5·h outside the faces of the column, at least four bars in each direction, at most 12 in (305 mm) apart (18.9.3.3).",
            "At least two tendons in each direction must pass through the critical section over the column (18.12.4).",
            "Punching is in R-3307. Stress limits in use and deflections need their own check.",
        ),
        sources=(
            aci318("18.7", "Tendon stress, Eq. (18-4) and (18-5)."),
            aci318("18.8", "Limits of the steel."),
            aci318("18.9", "Least bonded bars."),
            aci318("18.12", "Slabs."),
        ),
        related=(
            "mechanical/R-7606",
            "mechanical/R-7011",
            "mechanical/R-3307",
            "mechanical/R-3206",
        ),
        formula=_formula,
    )
)
