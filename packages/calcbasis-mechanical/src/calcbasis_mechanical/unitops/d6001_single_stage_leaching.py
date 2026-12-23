"""mechanical/D-6001 — leaching of a solid in one stage, with washes."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._common import BALANCE, COMPANION_EXTRACTION, positive, scope_error, share

CALC_ID = "mechanical/D-6001"


def _formula(v, ctx):
    inert = v["solids_mass"] * (1.0 - v["solute_fraction"] - v["liquid_fraction"])
    if inert <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: solute and liquid leave no insoluble solid.",
            hint="Their mass fractions must add up to less than 1.",
        )
    solute = v["solids_mass"] * v["solute_fraction"]
    liquid = solute + v["solids_mass"] * v["liquid_fraction"]
    held = v["retained_solution"] * inert
    if solute + v["solvent_mass"] * v["solvent_content"] <= 0.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: there is no solute.", hint="Give the mass fraction of the solute."
        )
    content, overflow, taken, first = 0.0, 0.0, 0.0, None
    remaining = solute
    for _ in range(int(v["stages"])):
        total = liquid + v["solvent_mass"]
        content = (remaining + v["solvent_mass"] * v["solvent_content"]) / total
        if total <= held:
            raise scope_error(
                CALC_ID,
                "the solids hold back all of the liquid: no extract runs off.",
                "Use more solvent, or drain or press the solids better.",
            )
        overflow += total - held
        taken += (total - held) * content
        liquid, remaining = held, held * content
        if first is None:
            first = content
    out = {
        "extract_mass": overflow,
        "extract_content": taken / overflow,
        "first_extract_content": first,
        "underflow_solution": held,
        "underflow_content": content,
        "solute_left": remaining,
        "inert_solid": inert,
        "solvent_used": v["stages"] * v["solvent_mass"],
    }
    if solute > 0.0:
        out["recovery"] = 1.0 - remaining / solute
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Leaching of a solid in one stage, with repeated washes",
        version="1.0.0",
        summary=(
            "Extract, its content and the recovery when a solid is leached with solvent and drained, once or "
            "several times with fresh solvent. The solution that stays in the drained solids sets the loss."
        ),
        keywords=(
            "leaching",
            "solid-liquid extraction",
            "oil extraction from seeds",
            "washing of solids",
            "retained solution",
            "underflow",
            "single stage leaching",
            "浸取",
            "固液萃取",
            "浸出",
            "洗涤",
            "底流持液",
            "油料浸出",
            "浸取率",
        ),
        inputs=(
            positive("solids_mass", "Mass of the solid fed. Masses can also be read as kg/h.", "kg", "m_F"),
            share("solute_fraction", "Mass fraction of the soluble substance in the solid fed.", "x_A"),
            share(
                "liquid_fraction",
                "Mass fraction of solvent already in the solid fed, for example water.",
                "x_L",
                required=False,
                default=0.0,
                default_reason="dry solid",
            ),
            positive("solvent_mass", "Solvent for each stage.", "kg", "S"),
            share(
                "solvent_content",
                "Mass fraction of the solute in the solvent used.",
                "y_S",
                required=False,
                default=0.0,
                default_reason="clean solvent",
            ),
            positive(
                "retained_solution",
                "Solution that stays in the drained solids, kg per kg of insoluble solid.",
                "1",
                "k_h",
            ),
            positive(
                "stages",
                "Number of times fresh solvent is added and drained.",
                "1",
                "N",
                required=False,
                default=1.0,
                default_reason="one stage",
                whole=True,
                hard_max=200.0,
            ),
        ),
        outputs=(
            Output("extract_mass", "Extract drained in all stages.", "kg", "V"),
            Output("extract_content", "Mass fraction of the solute in all extracts together.", "1", "y_V"),
            Output("first_extract_content", "Mass fraction of the solute in the first extract.", "1", "y_1"),
            Output("underflow_solution", "Solution left in the solids.", "kg", "L"),
            Output("underflow_content", "Mass fraction of the solute in that solution.", "1", "y_L"),
            Output("solute_left", "Solute left in the solids.", "kg", "m_r"),
            Output("recovery", "Share of the solute recovered.", "1", "η_A"),
            Output("inert_solid", "Insoluble solid.", "kg", "B"),
            Output("solvent_used", "Solvent used in all stages.", "kg", "S_t"),
        ),
        formulas=(
            "B = m_F·(1 − x_A − x_L), L = k_h·B",
            "T_1 = m_F·(x_A + x_L) + S, y_1 = (m_F·x_A + S·y_S)/T_1",
            "y_i = (L·y_(i−1) + S·y_S)/(L + S), i = 2 … N; y_L = y_N",
            "V = T_1 − L + (N − 1)·S, S_t = N·S",
            "y_V = [(T_1 − L)·y_1 + S·Σy_i]/V, sum from i = 2",
            "m_r = L·y_L, η_A = 1 − m_r/(m_F·x_A)",
        ),
        assumptions=(
            (
                "All of the solute dissolves, the solid does not adsorb it, and the solution in the drained "
                "solids is the same as the extract."
            ),
        ),
        limitations=(
            ("Solute inside whole cells or grains needs time to come out; the time is not part of this balance."),
            ("The solution held back depends on the grain, the liquid and the draining: measure it."),
            ("Washing in countercurrent needs less solvent."),
        ),
        sources=(
            COMPANION_EXTRACTION,
            BALANCE,
        ),
        related=(
            "mechanical/D-5102",
            "mechanical/S-6201",
        ),
        formula=_formula,
    )
)
