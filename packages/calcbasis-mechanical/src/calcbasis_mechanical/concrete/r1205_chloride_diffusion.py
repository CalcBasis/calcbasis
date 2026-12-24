"""mechanical/R-1205 — Chloride in concrete and time until the bars rust."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ..foundations._gb import positive, zero

CALC_ID = "mechanical/R-1205"
YEAR = 365.25 * 86400.0
fick = Source(
    title="Own derivation from Fick's second law of diffusion",
    publisher="CalcBasis",
    license_status="own_derivation",
    note="Solution for a thick body with a constant content at its surface. No coefficient of a code is used.",
)


def _formula(v, ctx):
    surface, start, critical = v["surface_content"], v["initial_content"], v["critical_content"]
    if start >= critical:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: initial_content is already above critical_content.",
            hint="Check both values. They need the same base, for example the mass of the binder.",
        )
    if surface <= start:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: surface_content must be above initial_content.",
            hint="Without this no chloride moves into the concrete.",
        )
    cover, ageing = v["cover"] / 1000.0, v["ageing_exponent"]
    age, reference = v["age"] * YEAR, v["reference_age"] * 86400.0
    if age < reference:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: age must not be below reference_age.",
            hint="The diffusion coefficient is known from the reference age on.",
        )
    rate = v["diffusion"] * (reference / age) ** ageing
    reach = 2.0 * math.sqrt(rate * age)
    content = start + (surface - start) * math.erfc(cover / reach)
    result = {"content": content, "utilization": 100.0 * content / critical, "mean_diffusion": rate}
    if content > critical * (1.0 + 1e-9):
        ctx.warn("bars_may_rust", "The chloride at the bars is above the critical content. The bars can rust.")
    if surface > critical:
        goal = (critical - start) / (surface - start)
        low, high = 0.0, 30.0
        for _ in range(200):
            z = (low + high) / 2.0
            if math.erfc(z) > goal:
                low = z
            else:
                high = z
        result["critical_depth"] = 1000.0 * z * reach
        base = (cover / (2.0 * z)) ** 2 / (v["diffusion"] * reference**ageing)
        years = base ** (1.0 / (1.0 - ageing)) / YEAR
        if years * YEAR >= reference:
            if years <= 1000.0:
                result["time_to_critical"] = years
            else:
                ctx.warn(
                    "very_long_time",
                    "The critical content needs more than 1000 years. No time is given, because the formula says nothing sure about such a time.",
                )
        else:
            ctx.warn(
                "very_short_time",
                "The critical content is reached before the reference age. The cover is far too small.",
            )
    else:
        ctx.warn(
            "never_critical",
            "The surface content is not above the critical content, so the bars stay below it for all time.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Chloride in concrete and time until the bars rust",
        version="1.0.0",
        summary="Chloride content at the bars after a number of years by diffusion, and the time until it reaches the critical content.",
        keywords=(
            "chloride",
            "diffusion",
            "Fick's second law",
            "corrosion",
            "durability",
            "service life",
            "sea water",
            "de-icing salt",
            "氯离子扩散",
            "菲克第二定律",
            "临界氯离子浓度",
            "钢筋锈蚀",
            "使用寿命",
        ),
        inputs=(
            positive("surface_content", "Chloride content at the surface.", "percent", "C_s"),
            zero(
                "initial_content",
                "Chloride that is in the concrete from the start.",
                "percent",
                "C_0",
                "concrete without chloride",
            ),
            positive(
                "critical_content",
                "Chloride content at which the bars start to rust, on the same base.",
                "percent",
                "C_cr",
            ),
            positive("cover", "Cover of the outermost bars.", "mm", "c"),
            positive("diffusion", "Diffusion coefficient at the reference age, from tests.", "m**2/s", "D_0"),
            Param(
                "ageing_exponent",
                "How fast the diffusion slows down with the age. 0 keeps it constant.",
                unit="1",
                symbol="m",
                default=0.0,
                default_reason="constant diffusion, the safe side",
                hard_min=0.0,
                hard_max=0.8,
            ),
            Param(
                "reference_age",
                "Age of the concrete in the diffusion test.",
                unit="day",
                symbol="t_0",
                default=28.0,
                default_reason="usual age of tests",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive("age", "Time in which the chloride moves in.", "year", "t"),
        ),
        outputs=(
            Output("content", "Chloride content at the bars.", "percent", "C"),
            Output("utilization", "Content at the bars over the critical content.", "percent", "η"),
            Output("time_to_critical", "Time until the critical content reaches the bars.", "year", "t_cr"),
            Output("critical_depth", "Depth that the critical content has reached.", "mm", "x_cr"),
            Output("mean_diffusion", "Mean diffusion coefficient over the time.", "m**2/s", "D_a"),
        ),
        formulas=(
            "C = C_0 + (C_s − C_0)·erfc(c/(2·√(D_a·t)))",
            "D_a = D_0·(t_0/t)^m",
            "x_cr = 2·z·√(D_a·t), erfc(z) = (C_cr − C_0)/(C_s − C_0)",
            "t_cr = ((c/(2·z))²/(D_0·t_0^m))^(1/(1 − m))",
            "η = C/C_cr",
        ),
        assumptions=(
            "The concrete is thick, wet all the time and has no cracks.",
            "The content at the surface is constant from the first day.",
            "The apparent diffusion coefficient falls with a power of the age.",
        ),
        limitations=(
            "Surface content, critical content, diffusion coefficient and ageing exponent come from tests or from a code for durability. Small changes of them change the time a lot.",
            "In the splash zone wetting and drying carry chloride deeper than diffusion alone.",
            "The time until the cover cracks off is longer than the time given here.",
        ),
        sources=(fick,),
        related=(
            "mechanical/R-1203",
            "mechanical/R-1101",
        ),
        formula=_formula,
    )
)
