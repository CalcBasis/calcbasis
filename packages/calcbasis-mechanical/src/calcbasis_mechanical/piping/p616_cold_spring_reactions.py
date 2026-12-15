"""mechanical/P-616 — anchor reactions of a cold-sprung piping system (ASME B31.3 para. 319.5.1)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-616"

B313_COLD_SPRING = Source(
    title="ASME B31.3, Process Piping, para. 319.5.1, maximum reactions for simple systems",
    license_status="method_cited",
    note="For a two-anchor system without intermediate restraints: at the maximum or minimum metal "
    "temperature R_m = R·(1 − 2C/3)·E_m/E_a; at installation temperature R_a = C·R or C₁·R, whichever is "
    "greater, with C₁ = 1 − S_h·E_a/(S_E·E_m). The 2/3 allows for cold spring that cannot be fully assured. "
    "Written from memory of the paragraph; the current edition was not read. Only the two-thirds credit was "
    "confirmed, from public articles on cold spring; the expressions for R_a and C₁ were not found in a "
    "readable public source. The same rule appears in ASME B31.1 para. 119.10.1.",
)


def _formula(v, ctx):
    r = v["reaction_range"]
    c = v["cold_spring_factor"]
    ea, em = v["modulus_installation"], v["modulus_operating"]
    sh, se = v["hot_allowable_stress"], v["displacement_stress_range"]
    hot = r * (1.0 - 2.0 * c / 3.0) * em / ea
    c1 = 1.0 - sh * ea / (se * em)
    if c1 < 0.0:
        c1 = 0.0
    cold = max(c, c1) * r
    if c1 > c:
        ctx.warn(
            "self_spring_governs",
            f"C₁ = {c1:.3f} is larger than the cold spring factor: the system yields or relaxes in service and "
            "springs itself, so the installation reaction is set by C₁, not by the cold spring applied.",
        )
    return {
        "operating_reaction": hot,
        "installation_reaction": cold,
        "self_spring_factor": c1,
        "operating_reaction_ratio": hot / r,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cold spring anchor reactions",
        version="1.0.0",
        summary=(
            "Anchor and equipment reactions of a cold-sprung two-anchor piping system by ASME B31.3 "
            "para. 319.5.1: the reaction at operating temperature, R_m = R·(1 − 2C/3)·E_m/E_a, and at "
            "installation temperature, the greater of C·R and C₁·R with C₁ = 1 − S_h·E_a/(S_E·E_m)."
        ),
        keywords=(
            "cold spring",
            "cold pull piping",
            "B31.3 319.5.1",
            "anchor reaction cold spring factor",
            "equipment nozzle load reduction",
            "冷紧",
            "冷紧比",
            "固定点反力",
        ),
        inputs=(
            Param(
                "reaction_range",
                "Reaction range R for the full displacement range with no cold spring, calculated with the "
                "modulus at installation temperature. A force or a moment; the results are in the same unit "
                "(read kN as kN·m for a moment).",
                unit="kN",
                symbol="R",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cold_spring_factor",
                "Cold spring factor C: 0 for none, 1 for 100 % of the expansion taken up at installation.",
                symbol="C",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "modulus_installation",
                "Modulus of elasticity at installation temperature (mechanical/P-110).",
                unit="GPa",
                symbol="E_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "modulus_operating",
                "Modulus of elasticity at the maximum or minimum metal temperature (mechanical/P-110).",
                unit="GPa",
                symbol="E_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "hot_allowable_stress",
                "Basic allowable stress S_h at the maximum metal temperature (mechanical/P-107).",
                unit="MPa",
                symbol="S_h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "displacement_stress_range",
                "Computed displacement stress range S_E of the system (mechanical/P-605).",
                unit="MPa",
                symbol="S_E",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("operating_reaction", "Reaction at the maximum or minimum metal temperature.", "kN", "R_m"),
            Output("installation_reaction", "Reaction at installation temperature.", "kN", "R_a"),
            Output("self_spring_factor", "Factor C₁, taken as 0 when the expression is negative.", "1", "C_1"),
            Output("operating_reaction_ratio", "R_m/R.", "1", "R_m/R", intermediate=True),
        ),
        formulas=(
            "R_m = R·(1 − 2·C/3)·E_m/E_a",
            "C₁ = 1 − S_h·E_a/(S_E·E_m), not less than 0",
            "R_a = max(C, C₁)·R",
        ),
        assumptions=(
            "Two anchors and no intermediate restraints.",
            "Only two-thirds of the design cold spring is credited at operating temperature.",
        ),
        limitations=(
            "Systems with intermediate restraints, or with more than two anchors, need each reaction worked "
            "out from a full analysis for the hot, cold and cold-sprung conditions.",
            "Cold spring changes reactions only. It gives no credit in the displacement stress range check "
            "(mechanical/P-605 against P-604).",
            "Written from memory of the Code paragraph; check against the edition that governs the job.",
        ),
        sources=(B313_COLD_SPRING,),
        related=("mechanical/P-605", "mechanical/P-604", "mechanical/P-602"),
        formula=_formula,
    )
)
