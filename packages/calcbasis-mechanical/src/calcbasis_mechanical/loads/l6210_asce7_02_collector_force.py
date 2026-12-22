"""mechanical/L-6210 — design force of collectors, ASCE 7-02 9.5.2.6.2.6 to 9.5.2.6.4.2."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-6210"


def _formula(v, ctx):
    warn_edition(ctx)
    q, category = v["seismic_axial"], v["design_category"]
    high = category in ("D", "E", "F")
    diaphragm = v["diaphragm_axial"] if v["diaphragm_axial"] is not None else 0.0
    special = v["overstrength_factor"] * q
    if v["capacity_limit"] is not None:
        special = min(special, v["capacity_limit"])
    if category in ("A", "B"):
        force = q
    elif v["light_frame"] == "yes":
        force = max(q * (1.25 if high and v["irregular"] == "yes" else 1.0), diaphragm)
    else:
        force = max(special, diaphragm if high else 0.0)
    if category not in ("A", "B") and v["diaphragm_axial"] is None and (high or v["light_frame"] == "yes"):
        ctx.warn(
            "diaphragm_force_missing", "The collector must also carry the diaphragm force F_px (mechanical/L-6208)."
        )
    return {"collector_force": force, "special_force": special, "force_ratio": force / q}


register(
    Calculation(
        id=CALC_ID,
        name="Design force of collectors and drag struts (ASCE 7-02)",
        version="1.0.0",
        summary="Axial design force of a collector (drag strut), its splices and connections to ASCE 7-02, by design category, with overstrength, diaphragm force and the exception for light-frame shear walls.",
        keywords=(
            "ASCE 7-02",
            "collector element",
            "drag strut",
            "collector force",
            "overstrength collector",
            "special seismic load",
            "light-frame shear wall",
            "美标地震",
            "集力构件",
            "拖曳构件",
        ),
        inputs=(
            Param(
                "seismic_axial",
                "Axial force in the collector from the seismic forces of the analysis.",
                unit="kN",
                symbol="Q_E",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "design_category",
                "Seismic design category (mechanical/L-6008).",
                kind="choice",
                choices=("A", "B", "C", "D", "E", "F"),
            ),
            Param(
                "overstrength_factor",
                "Overstrength factor of the system, from Table 9.5.2.2.",
                symbol="Ω_0",
                hard_min=1.0,
                hard_max=3.0,
            ),
            Param(
                "diaphragm_axial",
                "Axial force in the collector from the diaphragm force F_px (mechanical/L-6208).",
                unit="kN",
                symbol="Q_px",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "capacity_limit",
                "Largest force that the diaphragm and the other elements can transfer to the collector.",
                unit="kN",
                symbol="Q_cap",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "light_frame",
                "Structure braced entirely by light-frame shear walls.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="Other bracing.",
            ),
            Param(
                "irregular",
                "Plan irregularity type 1 to 4 or vertical irregularity type 4.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="No such irregularity.",
            ),
        ),
        outputs=(
            Output("collector_force", "Horizontal seismic design force of the collector.", "kN", "Q_c"),
            Output("special_force", "Special seismic load, with overstrength.", "kN", "Q_m"),
            Output("force_ratio", "Design force over the force of the analysis.", "1", "Q_c/Q_E"),
        ),
        formulas=(
            "Q_m = Ω_0 Q_E ≤ Q_cap",
            "A, B: Q_c = Q_E; C: Q_c = Q_m; D, E, F: Q_c = max(Q_m, Q_px)",
            "light-frame shear walls: Q_c = max(Q_E, Q_px), with 1.25 Q_E for irregular structures in D, E, F",
        ),
        assumptions=(
            "Only the horizontal seismic part is given; add ±0.2 S_DS D and gravity load (mechanical/L-6201).",
        ),
        limitations=(
            "The rule for light-frame walls refers to the diaphragm force alone; the force of the analysis is kept as a lower bound here.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02("9.5.2.6.2.6, 9.5.2.6.3.1, 9.5.2.6.4.1, 9.5.2.6.4.2", "Forces for collectors by design category."),
        ),
        related=(
            "mechanical/L-6201",
            "mechanical/L-6208",
        ),
        formula=_formula,
    )
)
