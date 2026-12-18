"""mechanical/G-4108 — equivalent uniform moment factors C_m, EN 1993-1-1 table B.3."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4108"

EN_1993 = Source(
    title="EN 1993-1-1:2005, Eurocode 3: Design of steel structures, Part 1-1: General rules and rules for buildings",
    publisher="CEN",
    license_status="method_cited",
    section="Annex B, table B.3",
    note="Equivalent uniform moment factors C_my, C_mz and C_mLT for a linear moment diagram (0.6 + 0.4·ψ ≥ 0.4) "
    "and for end moments combined with uniform or concentrated transverse load, from the ratios α_s = M_s/M_h "
    "or α_h = M_h/M_s; 0.9 for members buckling in a sway mode. Method cited; text not reproduced. "
    "Checked against the text of EN 1993-1-1:2005 (BS EN copy with the corrigenda) on 2026-12-18.",
)


def moment_factor(loading: str, psi: float, mh: float, ms: float) -> tuple[float, float | None, float | None]:
    """C_m, α_s and α_h (the ratio not used is None)."""
    uniform = loading == "uniform_load"
    if abs(ms) <= abs(mh):
        a = ms / mh
        if a >= 0.0:
            cm = 0.2 + 0.8 * a
        elif psi >= 0.0:
            cm = (0.1 if uniform else 0.0) - 0.8 * a
        else:
            cm = (0.1 * (1.0 - psi) if uniform else 0.2 * (-psi)) - 0.8 * a
        return max(cm, 0.4), a, None
    a = mh / ms
    base, slope = (0.95, 0.05) if uniform else (0.90, 0.10)
    if a >= 0.0 or psi >= 0.0:
        return base + slope * a, None, a
    return base + slope * a * (1.0 + 2.0 * psi), None, a


def _formula(v, ctx):
    loading = v["loading"]
    if loading == "sway_mode":
        return {"c_m": 0.9}
    psi = v["end_moment_ratio"]
    if psi is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID} needs end_moment_ratio (ψ) for this loading. No result is returned.",
            hint="ψ is the smaller end moment over the larger, between -1 and 1; use 1 when both are zero.",
        )
    if loading == "end_moments":
        return {"c_m": max(0.6 + 0.4 * psi, 0.4)}
    mh, ms = v["end_moment"], v["span_moment"]
    if mh is None or ms is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID} needs end_moment (M_h) and span_moment (M_s) when the member carries transverse load. "
            "No result is returned.",
            hint="Give both with their signs; M_h may be zero for a simply supported member.",
        )
    if mh == 0.0 and ms == 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: M_h and M_s are both zero, so there is no moment diagram. "
            "No result is returned.",
            hint="Give the moments of the member.",
        )
    cm, alpha_s, alpha_h = moment_factor(loading, psi, mh, ms)
    out = {"c_m": cm}
    if alpha_s is not None:
        out["alpha_s"] = alpha_s
    else:
        out["alpha_h"] = alpha_h
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Equivalent uniform moment factor C_m (EN 1993-1-1 table B.3)",
        version="1.0.0",
        summary=(
            "Equivalent uniform moment factor C_m (used as C_my, C_mz or C_mLT) of EN 1993-1-1 table B.3 for the "
            "method 2 interaction factors. For end moments only it is 0.6 + 0.4·ψ, not below 0.4. For end moments "
            "with uniform or concentrated transverse load it depends on the end moment M_h, the span moment M_s "
            "and ψ. For members buckling in a sway mode it is 0.9."
        ),
        keywords=(
            "EN 1993-1-1",
            "Eurocode 3",
            "table B.3",
            "equivalent uniform moment factor",
            "Cm",
            "Cmy",
            "CmLT",
            "beam-column",
            "欧标",
            "等效弯矩系数",
            "等效均布弯矩系数",
            "压弯构件",
        ),
        inputs=(
            Param(
                "loading",
                "end_moments: linear moment diagram between the end moments. uniform_load: end moments with uniform "
                "transverse load. concentrated_load: end moments with a concentrated transverse load. sway_mode: "
                "member buckling in a sway mode (0.9).",
                kind="choice",
                choices=("end_moments", "uniform_load", "concentrated_load", "sway_mode"),
            ),
            Param(
                "end_moment_ratio",
                "ψ, the smaller end moment over the larger with signs: 1 for uniform moment, -1 for equal and "
                "opposite end rotations (double curvature). Needed except for sway_mode.",
                symbol="ψ",
                required=False,
                hard_min=-1.0,
                hard_max=1.0,
            ),
            Param(
                "end_moment",
                "M_h, the larger end moment, with its sign. Needed with transverse load.",
                unit="kN*m",
                symbol="M_h",
                required=False,
            ),
            Param(
                "span_moment",
                "M_s, the moment in the span as drawn in table B.3, with its sign (opposite to M_h when the span "
                "sags and the ends hog). Needed with transverse load.",
                unit="kN*m",
                symbol="M_s",
                required=False,
            ),
        ),
        outputs=(
            Output("c_m", "Equivalent uniform moment factor.", "1", "C_m"),
            Output("alpha_s", "α_s = M_s/M_h, used when |M_s| ≤ |M_h|.", "1", "α_s", intermediate=True),
            Output("alpha_h", "α_h = M_h/M_s, used when |M_s| > |M_h|.", "1", "α_h", intermediate=True),
        ),
        formulas=(
            "end moments only: C_m = 0.6 + 0.4·ψ ≥ 0.4;   sway mode: C_m = 0.9",
            "α_s = M_s/M_h, 0 ≤ α_s ≤ 1: C_m = 0.2 + 0.8·α_s ≥ 0.4",
            "−1 ≤ α_s < 0, ψ ≥ 0, uniform load: C_m = 0.1 − 0.8·α_s ≥ 0.4",
            "−1 ≤ α_s < 0, ψ ≥ 0, concentrated load: C_m = −0.8·α_s ≥ 0.4",
            "−1 ≤ α_s < 0, ψ < 0, uniform load: C_m = 0.1·(1 − ψ) − 0.8·α_s ≥ 0.4",
            "−1 ≤ α_s < 0, ψ < 0, concentrated load: C_m = −0.2·ψ − 0.8·α_s ≥ 0.4",
            "α_h = M_h/M_s, α_h ≥ 0 or ψ ≥ 0, uniform load: C_m = 0.95 + 0.05·α_h",
            "α_h ≥ 0 or ψ ≥ 0, concentrated load: C_m = 0.90 + 0.10·α_h",
            "−1 ≤ α_h < 0, ψ < 0, uniform load: C_m = 0.95 + 0.05·α_h·(1 + 2·ψ)",
            "−1 ≤ α_h < 0, ψ < 0, concentrated load: C_m = 0.90 + 0.10·α_h·(1 + 2·ψ)",
        ),
        assumptions=(
            "The moment diagram is taken between the relevant braced points: about y-y for C_my, about z-z for "
            "C_mz, and between lateral restraints for C_mLT.",
        ),
        limitations=("Method 1 (Annex A, table A.2) uses different factors and is not covered.",),
        sources=(EN_1993,),
        related=("mechanical/G-4107", "mechanical/G-4105", "mechanical/G-4204"),
        formula=_formula,
    )
)
