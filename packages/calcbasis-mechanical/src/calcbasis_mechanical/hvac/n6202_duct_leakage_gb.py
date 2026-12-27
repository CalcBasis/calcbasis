"""mechanical/N-6202 — allowed air leakage of ducts."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_51251_DUCTS, JGJ_440_DUCTS, scope_error

CALC_ID = "mechanical/N-6202"


def _formula(v, ctx):
    pressure = v["pressure"]
    if v["service"] == "smoke_exhaust" or 500.0 < pressure <= 1500.0:
        factor = 0.0352
    elif pressure > 1500.0:
        factor = 0.0117
    else:
        factor = 0.1056
    specific = (1.0 if v["duct"] == "rectangular_metal" else 0.5) * factor * pressure**0.65
    allowed = specific * v["surface"]
    out = {"allowed_leakage": allowed, "specific_leakage": specific, "coefficient": factor}
    if v["measured_leakage"] is not None:
        out["use"] = v["measured_leakage"] / allowed
        if out["use"] > 1.0 + 1e-9:
            ctx.warn("test_failed", "The ducts leak more than allowed.")
    if v["system_flow"] is not None:
        out["share"] = allowed / v["system_flow"]
        if out["share"] >= 1.0:
            raise scope_error(CALC_ID, "the ducts could leak more than the system moves.", "Check surface and flow.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Allowed air leakage of ducts (GB 51251, JGJ/T 440)",
        version="1.0.1",
        summary=(
            "Air that a duct may leak at its working pressure after clause 6.3.3 of GB 51251, for low, medium and "
            "high pressure systems, metal or not, rectangular or round, with a check of a test and the share of "
            "the air flow."
        ),
        keywords=(
            "duct leakage",
            "air tightness of ducts",
            "leakage test",
            "low pressure duct",
            "medium pressure duct",
            "smoke exhaust duct",
            "风管漏风量",
            "允许漏风量",
            "严密性检验",
            "漏风量测试",
            "中压风管",
            "排烟风管",
        ),
        inputs=(
            Param(
                "duct",
                "Kind of duct: rectangular of metal, round of metal, or not of metal.",
                kind="choice",
                choices=("rectangular_metal", "round_metal", "non_metal"),
                default="rectangular_metal",
                default_reason="most common",
            ),
            Param(
                "service",
                "Service: ordinary air or smoke exhaust, which counts as medium pressure.",
                kind="choice",
                choices=("air", "smoke_exhaust"),
                default="air",
                default_reason="ordinary air",
            ),
            Param(
                "pressure",
                "Working pressure of the duct system, above or below that around it.",
                unit="Pa",
                symbol="p_w",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10000.0,
            ),
            Param("surface", "Surface of the ducts.", unit="m**2", symbol="A_d", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "measured_leakage",
                "Leakage measured at the working pressure.",
                unit="m**3/h",
                symbol="Q_m",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "system_flow",
                "Air flow of the system.",
                unit="m**3/h",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("allowed_leakage", "Air that the ducts may leak.", "m**3/h", "Q_a"),
            Output("specific_leakage", "Allowed leakage per surface.", "m**3/(h*m**2)", "L_a"),
            Output("coefficient", "Factor of the pressure class.", "1", "C_L"),
            Output("use", "Measured over allowed leakage.", "1", "η_L"),
            Output("share", "Allowed leakage over the air flow.", "1", "s_V"),
        ),
        formulas=(
            "C_L = 0.1056 up to 500 Pa, 0.0352 up to 1500 Pa and for all smoke exhaust, 0.0117 above",
            "L_a = f·C_L·p_w^0.65, f = 1 for rectangular metal ducts, otherwise 0.5",
            "Q_a = L_a·A_d",
            "η_L = Q_m/Q_a",
            "s_V = Q_a/V",
        ),
        assumptions=(
            "The whole surface stands under the working pressure.",
            "p_w is in Pa and L_a in m³/(h·m²).",
        ),
        limitations=(
            "The standard counts smoke exhaust ducts as medium pressure at any pressure, also above 1500 Pa.",
            "JGJ/T 440 has the same limit for the low pressure ducts of fresh air systems in dwellings.",
            ("Tests follow JGJ/T 141, which was not read. For European and American classes see mechanical/Q-6107."),
        ),
        sources=(
            GB_51251_DUCTS,
            JGJ_440_DUCTS,
        ),
        related=(
            "mechanical/Q-6107",
            "mechanical/N-6201",
        ),
        formula=_formula,
    )
)
