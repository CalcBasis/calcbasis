"""mechanical/G-4303 — stiffness reduction and notional loads of the direct analysis method, AISC 360 chapter C."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4303"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_C2 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, chapter C, sections C2.2b (notional "
    "loads) and C2.3 (adjustments to stiffness)",
    publisher="AISC",
    license_status="method_cited",
    note="All stiffnesses that contribute to stability are multiplied by 0.80, and flexural stiffnesses also by "
    "τ_b: τ_b = 1.0 when α·P_r/P_ns ≤ 0.5, otherwise 4·(α·P_r/P_ns)·(1 − α·P_r/P_ns). Notional load "
    "N_i = 0.002·α·Y_i at each level. τ_b may be taken as 1.0 if an extra notional load of 0.001·α·Y_i is "
    "applied. α = 1.0 (LRFD) or 1.6 (ASD). Method cited; text not reproduced. "
    "Checked against the text of ANSI/AISC 360-16 (printing of July 7, 2016) on 2026-12-18; the 2022 "
    "edition was not read.",
)


def tau_b(ratio):
    """Stiffness reduction parameter for α·P_r/P_ns = ratio."""
    return 1.0 if ratio <= 0.5 else 4.0 * ratio * (1.0 - ratio)


def _formula(v, ctx):
    if v["design_basis"] not in ("LRFD", "ASD"):
        raise CalcError("invalid_value", "design_basis must be LRFD or ASD.", hint="Use 'LRFD' or 'ASD'.")
    alpha = 1.0 if v["design_basis"] == "LRFD" else 1.6
    ratio = alpha * v["required_axial"] / v["axial_yield_strength"]
    if ratio >= 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: α·P_r is {ratio:.2f} times P_ns, so the cross-section "
            "has no compressive strength left. No result is returned.",
            hint="Choose a larger member.",
        )
    tau = tau_b(ratio)
    out = {
        "tau_b": tau,
        "flexural_stiffness_factor": 0.8 * tau,
        "axial_stiffness_factor": 0.8,
        "load_ratio": ratio,
    }
    if v["gravity_load"] is not None:
        out["notional_load"] = 0.002 * alpha * v["gravity_load"]
        out["additional_notional_load"] = 0.001 * alpha * v["gravity_load"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Direct analysis method: stiffness reduction and notional loads (AISC 360 C2)",
        version="1.0.0",
        summary=(
            "The two adjustments that the direct analysis method of AISC 360 makes to the structural model: "
            "stiffness reduced to 0.80·τ_b·EI in bending and 0.80·EA axially, and a notional lateral load of "
            "0.002·α·Y_i at each level for the initial out-of-plumbness. τ_b drops below 1 once the axial "
            "force passes half the cross-section strength."
        ),
        keywords=(
            "AISC 360",
            "direct analysis method",
            "tau_b",
            "stiffness reduction",
            "notional load",
            "0.002 Yi",
            "chapter C",
            "0.8 EI",
            "美标",
            "直接分析法",
            "刚度折减",
            "名义水平荷载",
            "假想水平力",
        ),
        inputs=(
            Param("required_axial", "Required axial compression of the member.", unit="kN", symbol="P_r", hard_min=0.0),
            Param(
                "axial_yield_strength",
                "Cross-section compressive strength: F_y·A_g, or F_y·A_e for a slender-element section.",
                unit="kN",
                symbol="P_ns",
                **_POS,
            ),
            Param("design_basis", "LRFD or ASD.", kind="choice", choices=("LRFD", "ASD")),
            Param(
                "gravity_load",
                "Gravity load applied at the level, from the load combination in use. Optional.",
                unit="kN",
                symbol="Y_i",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("tau_b", "Stiffness reduction parameter.", "1", "τ_b"),
            Output("flexural_stiffness_factor", "0.80·τ_b, applied to EI.", "1"),
            Output("notional_load", "Notional lateral load at the level, 0.002·α·Y_i.", "kN", "N_i"),
            Output("axial_stiffness_factor", "0.80, applied to EA and other stiffnesses.", "1", intermediate=True),
            Output(
                "additional_notional_load",
                "Extra notional load 0.001·α·Y_i that allows τ_b = 1.0 to be used instead.",
                "kN",
                intermediate=True,
            ),
            Output("load_ratio", "α·P_r/P_ns.", "1", intermediate=True),
        ),
        formulas=(
            "τ_b = 1.0 when α·P_r/P_ns ≤ 0.5",
            "τ_b = 4·(α·P_r/P_ns)·(1 − α·P_r/P_ns) otherwise",
            "EI* = 0.80·τ_b·EI;   EA* = 0.80·EA",
            "N_i = 0.002·α·Y_i;   α = 1.0 (LRFD),   1.6 (ASD)",
        ),
        assumptions=(
            "Notional loads act in the direction that adds to the destabilizing effect.",
            "Where the ratio of second-order to first-order drift is 1.7 or less with reduced stiffness, the "
            "notional loads need only be applied in gravity-only combinations.",
        ),
        limitations=(
            "The reduced stiffness is for strength checks only, not for drift or vibration.",
            "Initial imperfections may be modelled directly instead of using notional loads.",
        ),
        sources=(AISC_C2,),
        related=("mechanical/G-4301", "mechanical/G-4302", "mechanical/G-4307"),
        formula=_formula,
    )
)
