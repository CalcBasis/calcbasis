"""mechanical/D-5106 — countercurrent stages with a curved equilibrium line."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import EQUILIBRIUM_STEPS, LOADING, positive, scope_error, share

CALC_ID = "mechanical/D-5106"

STAGE_LIMIT = 200


def _formula(v, ctx):
    limit, k = v["greatest_loading"], v["equilibrium_constant"]
    xf, ys = v["feed_concentration"], v["solvent_concentration"]
    xr = v["raffinate_concentration"]
    if not xr < xf:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the raffinate must be weaker than the feed.", hint="Swap the values."
        )

    def loading(x: float) -> float:
        return limit * k * x / (1.0 + k * x)

    if ys >= loading(xr):
        raise scope_error(
            CALC_ID,
            f"the solvent brings {ys:.4g} kg/m³, more than the {loading(xr):.4g} in balance with the raffinate.",
            "Strip the solvent better or allow a stronger raffinate.",
        )
    # the curve bends down, so the lines touch first at the feed end
    least = (xf - xr) / (loading(xf) - ys)
    chosen = v["phase_ratio"]
    ratio = v["ratio_factor"] * least if chosen is None else chosen
    if ratio <= least * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID, f"a phase ratio of {ratio:.4g} is not above the least one, {least:.4g}.", "Use more solvent."
        )
    ye = ys + (xf - xr) / ratio
    efficiency = v["stage_efficiency"]
    if efficiency <= 0.0:
        raise scope_error(CALC_ID, "a stage without efficiency does nothing.", "Give an efficiency above 0.")
    # from the raffinate end: x leaves stage j, y enters it
    x, y, stages, last = xr, ys, 0, 0.0
    while x < xf * (1.0 - 1e-12):
        if stages == STAGE_LIMIT:
            raise scope_error(CALC_ID, f"more than {STAGE_LIMIT} stages are needed.", "Use more solvent.")
        out = y + efficiency * (loading(x) - y)
        before = xr + ratio * (out - ys)
        last = (xf - x) / (before - x)
        stages += 1
        x, y = before, out
    whole = stages
    exact = stages - 1 + min(last, 1.0)
    return {
        "stages": whole,
        "stages_exact": exact,
        "least_phase_ratio": least,
        "phase_ratio_result": ratio,
        "solvent_flow": ratio * v["feed_flow"],
        "extract_concentration": ye,
        "loading_share": ye / limit,
        "extracted_share": 1.0 - xr / xf,
        "extracted_mass": v["feed_flow"] * (xf - xr),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Countercurrent extraction stages with a curved equilibrium line",
        version="1.0.0",
        summary=(
            "Least solvent ratio and number of countercurrent stages when the solvent has a limited capacity, as "
            "with extractants for metals, by stepping between the operating line and the equilibrium curve."
        ),
        keywords=(
            "McCabe-Thiele extraction",
            "minimum solvent ratio",
            "extraction isotherm stages",
            "organic to aqueous ratio",
            "copper extraction stages",
            "萃取级数",
            "最小溶剂比",
            "相比",
            "麦凯布蒂利",
            "铜萃取级数",
            "负载有机相",
        ),
        inputs=(
            positive("feed_flow", "Feed.", "m**3/h", "Q_F"),
            positive("feed_concentration", "Solute in the feed.", "kg/m**3", "X_F"),
            positive("raffinate_concentration", "Solute allowed in the raffinate.", "kg/m**3", "X_R"),
            Param(
                "solvent_concentration",
                "Solute in the solvent fed.",
                unit="kg/m**3",
                symbol="Y_S",
                required=False,
                default=0.0,
                default_reason="fresh solvent",
                hard_min=0.0,
            ),
            positive(
                "greatest_loading",
                "Greatest concentration the solvent can take, from mechanical/D-5006.",
                "kg/m**3",
                "Y_m",
            ),
            positive(
                "equilibrium_constant",
                "Equilibrium constant of the isotherm, from mechanical/D-5006.",
                "m**3/kg",
                "K_L",
            ),
            positive(
                "phase_ratio",
                "Volume of solvent per volume of feed. Give it, or a factor on the least ratio.",
                "1",
                "R",
                required=False,
            ),
            Param(
                "ratio_factor",
                "Phase ratio over the least one, used if no phase ratio is given.",
                unit="1",
                symbol="f_R",
                required=False,
                default=1.3,
                default_reason="common first choice",
                hard_min=1.0,
                hard_min_exclusive=True,
                hard_max=1000.0,
            ),
            share(
                "stage_efficiency",
                "Efficiency of a stage, on the solvent side.",
                "η",
                required=False,
                default=1.0,
                default_reason="equilibrium stages",
            ),
        ),
        outputs=(
            Output("stages", "Number of stages, rounded up.", "1", "N"),
            Output("stages_exact", "Number of stages with the part of the last one.", "1", "N_x"),
            Output("least_phase_ratio", "Least phase ratio, which needs endless stages.", "1", "R_min"),
            Output("phase_ratio_result", "Phase ratio used.", "1", "R_u"),
            Output("solvent_flow", "Solvent.", "m**3/h", "Q_S"),
            Output("extract_concentration", "Solute in the extract.", "kg/m**3", "Y_E"),
            Output("loading_share", "Extract over the greatest concentration.", "1", "y_L"),
            Output("extracted_share", "Share of the solute extracted.", "1", "y"),
            Output("extracted_mass", "Solute extracted.", "kg/h", "m_e"),
        ),
        formulas=(
            "Y*(X) = Y_m·K_L·X/(1 + K_L·X)",
            "R_min = (X_F − X_R)/[Y*(X_F) − Y_S], R_u = R, or R_u = f_R·R_min",
            "Y_E = Y_S + (X_F − X_R)/R_u, Q_S = R_u·Q_F",
            "Y_j = Y_{j+1} + η·[Y*(X_j) − Y_{j+1}], X_{j−1} = X_R + R_u·(Y_j − Y_S), from X_N = X_R until X_0 ≥ X_F",
            "y_L = Y_E/Y_m, y = 1 − X_R/X_F, m_e = Q_F·(X_F − X_R)",
        ),
        assumptions=(
            ("The two liquids do not mix and keep their volumes."),
            ("The equilibrium follows the isotherm of an extractant with a limited capacity."),
        ),
        limitations=(
            (
                "For metals the pH falls from stage to stage and moves the isotherm, so use an isotherm measured "
                "with the acid of the real process."
            ),
            ("For a constant distribution ratio use mechanical/D-5103; the results then agree for a very large Y_m."),
        ),
        sources=(
            EQUILIBRIUM_STEPS,
            LOADING,
        ),
        related=(
            "mechanical/D-5006",
            "mechanical/D-5103",
            "mechanical/D-5005",
        ),
        formula=_formula,
    )
)
