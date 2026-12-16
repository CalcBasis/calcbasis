"""mechanical/P-604 — ASME B31.3 allowable displacement stress range S_A."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-604"
STRESS_CAP = 138.0  # MPa (20 ksi), cap on S_c and S_h when f > 1

B313_302 = Source(
    title="ASME B31.3, Process Piping, para. 302.3.5, allowable displacement stress range",
    license_status="method_cited",
    note="S_A = f·(1.25·S_c + 0.25·S_h); when S_h exceeds S_L the difference may be added: "
    "S_A = f·(1.25·(S_c + S_h) − S_L). Stress range factor f = 6·N^(−0.2), not above f_m, where f_m is 1.0 in "
    "general and 1.2 for ferrous materials with a tensile strength of 517 MPa or less at metal temperatures up "
    "to 371 °C; with f above 1, S_c and S_h are limited to 138 MPa. The minimum of f is 0.15, added in the 2004 "
    "edition as an endurance limit (Becht Engineering, 'Changes to f Factor in the 2022 Edition of ASME "
    "B31.3'). The same article reports that the 2022 edition changed the curve for high cycle counts so that "
    "0.15 is reached at about 2.4 million cycles instead of about 100 million; that newer curve is not used "
    "here. Restated from general knowledge of the code, not read against the current edition.",
)

F_MIN = 0.15  # lower limit of f in B31.3 302.3.5(d): the value for an indefinitely large number of cycles


def _formula(v, ctx):
    cycles, fm = v["equivalent_cycles"], v["maximum_factor"]
    f_raw = 6.0 * cycles**-0.2
    f = max(min(f_raw, fm), F_MIN)
    sc, sh = v["allowable_stress_cold"], v["allowable_stress_hot"]
    if f > 1.0:
        if sc > STRESS_CAP or sh > STRESS_CAP:
            ctx.warn(
                "stress_capped",
                f"With f above 1 the code limits S_c and S_h to {STRESS_CAP:g} MPa in this equation; the cap "
                "was applied.",
            )
        sc, sh = min(sc, STRESS_CAP), min(sh, STRESS_CAP)
    out = {"stress_range_factor": f, "allowable_displacement_stress_range": f * (1.25 * sc + 0.25 * sh)}
    sl = v["sustained_stress"]
    if sl is not None:
        if sl > sh:
            ctx.warn(
                "sustained_stress_exceeds_allowable",
                f"S_L ({sl:g} MPa) is above S_h ({sh:g} MPa): the sustained stress check fails, and the liberal "
                "equation is not used.",
            )
        else:
            out["liberal_allowable_stress_range"] = f * (1.25 * (sc + sh) - sl)
    if f_raw < F_MIN:
        ctx.warn(
            "very_high_cycles",
            f"6·N^-0.2 = {f_raw:.3f} for {cycles:g} cycles is below {F_MIN:g}, the minimum of f in the code, "
            f"which stands for an indefinitely large number of cycles; f = {F_MIN:g} was used.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="ASME B31.3 allowable displacement stress range",
        version="1.1.0",
        summary=(
            "Allowable displacement (expansion) stress range of ASME B31.3, S_A = f·(1.25·S_c + 0.25·S_h), with "
            "the stress range factor f = 6·N^(−0.2) for the number of equivalent full temperature cycles, and "
            "the liberal form that adds the unused part of the sustained stress allowance."
        ),
        keywords=(
            "allowable expansion stress",
            "displacement stress range",
            "SA B31.3",
            "stress range factor f",
            "liberal allowable",
            "许用位移应力范围",
            "应力范围系数",
            "二次应力许用值",
        ),
        inputs=(
            Param(
                "allowable_stress_cold",
                "Basic allowable stress S_c at the minimum metal temperature of the cycle (usually ambient). "
                "No default.",
                unit="MPa",
                symbol="S_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowable_stress_hot",
                "Basic allowable stress S_h at the maximum metal temperature of the cycle. No default.",
                unit="MPa",
                symbol="S_h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "equivalent_cycles",
                "Equivalent number of full displacement cycles N over the life of the piping.",
                symbol="N",
                default=7000.0,
                default_reason="7000 cycles, about one cycle a day for 20 years, is the count up to which f = 1",
                hard_min=1.0,
            ),
            Param(
                "sustained_stress",
                "Sustained longitudinal stress S_L (mechanical/P-606). Optional; gives the liberal allowable.",
                unit="MPa",
                symbol="S_L",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "maximum_factor",
                "Upper limit f_m of the stress range factor.",
                symbol="f_m",
                default=1.0,
                default_reason="1.0 applies generally; 1.2 is allowed only for ferrous materials with tensile "
                "strength up to 517 MPa at metal temperatures up to 371 °C",
                hard_min=1.0,
                hard_max=1.2,
            ),
        ),
        outputs=(
            Output("allowable_displacement_stress_range", "Allowable displacement stress range.", "MPa", "S_A"),
            Output(
                "liberal_allowable_stress_range",
                "Allowable range with the unused sustained allowance added, when S_L is given.",
                "MPa",
                "S_A,lib",
            ),
            Output("stress_range_factor", "Stress range factor.", "1", "f"),
        ),
        formulas=(
            "f = 6·N^(−0.2), 0.15 ≤ f ≤ f_m",
            "S_A = f·(1.25·S_c + 0.25·S_h)",
            "S_A = f·(1.25·(S_c + S_h) − S_L)",
        ),
        assumptions=(
            "S_c and S_h are basic allowable stresses without the weld quality factor.",
            "N combines cycles of different range by the code's equivalent-cycle rule, done by the user.",
        ),
        limitations=(
            "Does not compute N from a load spectrum.",
            "Uses f = 6·N^(−0.2) of the editions before 2022. The 2022 edition lowers f for high cycle counts "
            "(0.15 from about 2.4 million cycles); above roughly 7000 cycles check the edition in force.",
            "Restated from general knowledge of the code; confirm against the governing edition.",
        ),
        sources=(B313_302,),
        related=("mechanical/P-605", "mechanical/P-606", "mechanical/P-612"),
        formula=_formula,
    )
)
