"""mechanical/L-3107 — external pressure on multispan roofs, EN 1991-1-4 7.2.7."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en_wind import en1991_1_4

CALC_ID = "mechanical/L-3107"


def _factor(shape: str, span: int) -> float:
    """Figure 7.10: factor on c_pe of the individual span, counted from the windward side."""
    if shape == "duopitch_ridges":  # c: half span first, then troughs
        return 1.0 if span <= 2 else 0.6
    return {1: 1.0, 2: 0.8}.get(span, 0.6)


def _formula(v, ctx):
    shape, span, c = v["roof_shape"], int(v["span_number"]), v["pressure_coefficient"]
    rising = shape == "monopitch_low_eaves_windward"
    if rising and c > 0.0 and span > 1:
        used, factor = -0.4, None
    else:
        factor = _factor(shape, span)
        used = factor * c
    if rising and span > 1:
        ctx.warn("two_cases", "Check both signs of c_pe on the first span (Figure 7.10 b, note 1).")
    out = {"modified_coefficient": used}
    if factor is not None:
        out["position_factor"] = factor
    if v["peak_pressure"] is not None:
        out["external_pressure"] = used * v["peak_pressure"]
        if v["base_area"] is not None:
            out["minimum_horizontal_force"] = 0.05 * v["peak_pressure"] * v["base_area"]
    elif v["base_area"] is not None:
        raise CalcError(
            "missing_input", f"{CALC_ID}: base_area needs peak_pressure.", hint="q_p(z_e) from mechanical/L-3005."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wind pressure on multispan and sawtooth roofs (EN 1991-1-4)",
        version="1.0.0",
        summary="External pressure coefficient of each span of a sawtooth or multispan duopitch roof from the coefficient of the single roof, and the minimum horizontal force, by EN 1991-1-4 7.2.7 and Figure 7.10.",
        keywords=(
            "EN 1991-1-4",
            "multispan roof",
            "sawtooth roof",
            "shed roof",
            "external pressure coefficient",
            "wind on industrial hall",
            "多跨屋面风压",
            "锯齿形屋面",
            "欧标外压系数",
            "连跨厂房",
        ),
        inputs=(
            Param(
                "roof_shape",
                "monopitch_high_eaves_windward: each slope falls away from the wind (Figure 7.10 a); monopitch_low_eaves_windward: each slope rises from the wind (b); duopitch_ridges: starts with a rising half span (c); duopitch_troughs: starts with a whole trough (d).",
                kind="choice",
                choices=(
                    "monopitch_high_eaves_windward",
                    "monopitch_low_eaves_windward",
                    "duopitch_ridges",
                    "duopitch_troughs",
                ),
            ),
            Param(
                "span_number",
                "Number of the span from the windward side. For duopitch_ridges the first half span is number 1.",
                symbol="n",
                whole=True,
                hard_min=1,
                hard_max=100,
            ),
            Param(
                "pressure_coefficient",
                "External pressure coefficient of the single roof. For monopitch_low_eaves_windward its sign on the first span decides. For duopitch_ridges: monopitch roof for number 1, trough roof for the others.",
                symbol="c_pe",
                hard_min=-10.0,
                hard_max=1.0,
            ),
            Param(
                "peak_pressure",
                "Peak velocity pressure at the reference height, the height h of the structure.",
                unit="kN/m^2",
                symbol="q_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "base_area",
                "Base area of the multispan roof, for the minimum horizontal force.",
                unit="m^2",
                symbol="A_shed",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("modified_coefficient", "External pressure coefficient of this span.", "1", "c_pe,n"),
            Output("external_pressure", "External pressure on this span; negative is suction.", "kN/m^2", "w_e"),
            Output("minimum_horizontal_force", "Least total horizontal force on the roof.", "kN", "F_h,min"),
            Output("position_factor", "Factor on the coefficient of the single roof.", "1", "k_n"),
        ),
        formulas=(
            "c_pe,n = k_n c_pe",
            "figure a, d and b with c_pe < 0: k_n = 1.0, 0.8, 0.6, 0.6 ...; figure c: k_n = 1.0, 1.0, 0.6, 0.6 ...",
            "figure b with c_pe > 0 on the first span: c_pe,n = −0.4 from the second span",
            "w_e = c_pe,n q_p",
            "F_h,min = 0.05 q_p A_shed",
        ),
        assumptions=("Wind at right angles to the ridges (0° and 180°).",),
        limitations=(
            "Zones F, G and J count only for the upwind face; zones H and I for each span.",
            "The coefficients of the single roof come from EN 1991-1-4 7.2.4 and 7.2.5 and are inputs.",
            "Internal pressure is added with mechanical/L-3109.",
        ),
        sources=(
            en1991_1_4(
                "7.2.7 and Figure 7.10",
                "Factors 1.0, 0.8 and 0.6, value −0.4 and minimum force 0.05 q_p A_shed read from the figure.",
            ),
        ),
        related=(
            "mechanical/L-3005",
            "mechanical/L-3109",
        ),
        formula=_formula,
    )
)
