"""mechanical/L-3209 — vertical cylinders in a row, EN 1991-1-4 7.9.3."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en_wind import END_EFFECT, PEAK_PRESSURE, en1991_1_4, length

CALC_ID = "mechanical/L-3209"


def row_factor(ratio: float) -> float:
    """Table 7.14, ratio = a/b from 2.5."""
    if ratio < 3.5:
        return 1.15
    return max((210.0 - ratio) / 180.0, 1.0)


def _formula(v, ctx):
    ratio = v["spacing"] / v["diameter"]
    if ratio < 2.5 * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a/b = {ratio:.3g} is below 2.5; the code leaves κ to the National Annex.",
            hint="Take κ from the National Annex or a test.",
        )
    k = row_factor(ratio)
    out = {
        "row_factor": k,
        "force_coefficient": v["basic_coefficient"] * v["end_effect_factor"] * k,
        "spacing_ratio": ratio,
    }
    if v["velocity_pressure"] is not None:
        out["line_load"] = out["force_coefficient"] * v["velocity_pressure"] * v["diameter"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wind on cylinders in a row (EN 1991-1-4)",
        version="1.0.0",
        summary=(
            "Factor κ of EN 1991-1-4 Table 7.14 for vertical circular cylinders in a row (stacks, silos, vessels, "
            "tanks) by spacing over diameter, and the force coefficient c_f = c_f,0 ψ_λ κ of each cylinder."
        ),
        keywords=(
            "EN 1991-1-4",
            "cylinders in a row",
            "group of chimneys",
            "silo row",
            "kappa factor",
            "成排圆柱",
            "成排烟囱风荷载",
            "筒仓成排",
        ),  # fmt: skip
        inputs=(
            length("diameter", "Diameter of the cylinders.", "b"),
            length("spacing", "Centre distance of neighbouring cylinders.", "a"),
            Param(
                "basic_coefficient",
                "Force coefficient c_f,0 of a single cylinder (mechanical/L-3208).",
                symbol="c_f,0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),  # fmt: skip
            END_EFFECT,
            Param(
                "velocity_pressure",
                "Peak velocity pressure, for the load per metre.",
                unit=PEAK_PRESSURE.unit,
                symbol=PEAK_PRESSURE.symbol,
                hard_min=0.0,
                required=False,
            ),  # fmt: skip
        ),
        outputs=(
            Output("row_factor", "Factor for the row arrangement.", "1", "κ"),
            Output("force_coefficient", "Force coefficient of each cylinder.", "1", "c_f"),
            Output("line_load", "Wind load per unit height of each cylinder.", "kN/m", "f_w"),
            Output("spacing_ratio", "Spacing over diameter.", "1", "a/b", intermediate=True),
        ),
        formulas=(
            "κ = 1.15 (2.5 ≤ a/b < 3.5), (210 − a/b)/180 (3.5 ≤ a/b ≤ 30), 1.0 (a/b > 30)",
            "c_f = c_f,0 ψ_λ κ",
            "f_w = c_f q_p b",
        ),
        assumptions=("κ is for the most unfavourable wind direction.",),
        limitations=(
            "Vertical cylinders of the same diameter in one row.",
            "The pressure distribution around the circumference (Figure 7.27) is not given.",
            "Interference galloping and vortex resonance of rows need their own checks.",
        ),
        sources=(
            en1991_1_4("7.9.3, expression (7.21), Table 7.14", "κ by a/b; for a/b below 2.5 see the National Annex."),
        ),
        related=("mechanical/L-3208", "mechanical/L-3310", "mechanical/L-3213"),
        formula=_formula,
    )
)
