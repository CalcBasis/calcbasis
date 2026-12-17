"""mechanical/V-1308 — whether a leak test is required and the gas tightness test pressure (GB/T 150.1)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-1308"

GB150 = Source(
    title="GB/T 150.1-2024 压力容器 第1部分：通用要求, 5.7 泄漏试验（2011 版 4.7）",
    license_status="method_cited",
    note="Clauses 4.7.1 to 4.7.5 were read in the public copy of the standard at law.resource.org: leak "
    "tests comprise the gas tightness test and ammonia, halogen and helium leak tests; vessels whose medium "
    "is of extreme or high toxicity, or which may not leak even slightly, are leak tested after passing the "
    "pressure test; the designer states the method and requirements; and the gas tightness test pressure "
    "equals the design pressure. Checked on 2026-12-17 against clauses 5.7.1 to 5.7.5 of the 2024 edition, which "
    "read the same; toxicity classes there follow GB/T 42594. HG/T 20584, named in some specifications "
    "for further detail, was not read and nothing from it is used.",
)

TOXICITY = ("extreme", "high", "moderate", "mild_or_none")
LEAKAGE = ("not_tolerated", "tolerated")


def _formula(v, ctx):
    required = v["toxicity"] in ("extreme", "high") or v["slight_leakage"] == "not_tolerated"
    if not required:
        ctx.warn(
            "leak_test_not_required_by_code",
            "The standard does not require a leak test for this medium; the purchaser or the process may still "
            "ask for one.",
        )
    return {"tightness_test_pressure": v["design_pressure"], "leak_test_required": 1.0 if required else 0.0}


register(
    Calculation(
        id=CALC_ID,
        name="Leak test requirement and gas tightness test pressure (GB/T 150.1)",
        version="1.0.1",
        summary=(
            "Tells whether GB/T 150.1 requires a leak test after the pressure test, from the toxicity of the "
            "medium and whether slight leakage is tolerated, and gives the gas tightness test pressure, which "
            "equals the design pressure."
        ),
        keywords=(
            "leak test",
            "gas tightness test",
            "tightness test pressure",
            "air tightness test",
            "GB 150 leak test",
            "气密性试验",
            "泄漏试验",
            "气密试验压力",
            "氨检漏",
        ),
        inputs=(
            Param(
                "design_pressure",
                "Design pressure of the vessel.",
                unit="MPa",
                symbol="p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "toxicity",
                "Toxicity class of the medium (extreme, high, moderate, mild or none).",
                kind="choice",
                choices=TOXICITY,
            ),
            Param(
                "slight_leakage",
                "Whether the service tolerates slight leakage.",
                kind="choice",
                choices=LEAKAGE,
            ),
        ),
        outputs=(
            Output("tightness_test_pressure", "Gas tightness test pressure.", "MPa", "p_L"),
            Output("leak_test_required", "1 if the standard requires a leak test, 0 if not.", "1", "n_L"),
        ),
        formulas=("p_L = p",),
        assumptions=("The vessel has passed its pressure test before the leak test.",),
        limitations=(
            "The method (gas tightness, ammonia, halogen or helium) and its acceptance requirements are set by "
            "the designer and are not chosen here.",
            "Safety accessories are normally fitted for the gas tightness test; set pressures are not checked.",
        ),
        sources=(GB150,),
        related=("mechanical/V-1305", "mechanical/V-1307", "mechanical/V-1001"),
        formula=_formula,
    )
)
