"""mechanical/Q-6107 — air leakage of ducts by class."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import DUCT_LEAKAGE, LEAKAGE_US, one_of, scope_error

CALC_ID = "mechanical/Q-6107"


CLASSES = {"A": 0.027, "B": 0.009, "C": 0.003, "D": 0.001}  # L/(s·m²) at 1 Pa
CLASS_ONE = 0.3048**3 / 60.0 * 1000.0 / (100.0 * 0.3048**2)  # 1 cfm per 100 ft² in L/(s·m²)
INCH_WATER = 249.08891  # Pa


def _formula(v, ctx):
    american = CLASS_ONE / INCH_WATER**0.65
    if one_of(CALC_ID, v, ("european_class", "leakage_class")) == "european_class":
        coefficient = CLASSES[v["european_class"]]
    else:
        coefficient = v["leakage_class"] * american
    surface = v["surface"]
    specific = coefficient * v["pressure"] ** 0.65
    leakage = 3.6 * specific * surface
    out = {
        "leakage": leakage,
        "specific_leakage": specific,
        "coefficient": coefficient,
        "equal_leakage_class": coefficient / american,
    }
    if v["system_flow"] is not None:
        out["share"] = leakage / v["system_flow"]
        if out["share"] >= 1.0:
            raise scope_error(
                CALC_ID, "the ducts would leak more than the fan moves.", "Check surface and system_flow."
            )
        if out["share"] > 0.05:
            ctx.warn("large_leakage", "More than 5 % of the air is lost: choose a tighter class.")
    if (v["measured_leakage"] is None) != (v["test_pressure"] is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: a test needs measured_leakage and test_pressure.", hint="Give both."
        )
    if v["measured_leakage"] is not None:
        scale = v["test_pressure"] ** 0.65
        allowed = 3.6 * coefficient * scale * surface
        out["allowed_test_leakage"] = allowed
        out["measured_class"] = v["measured_leakage"] / (3.6 * surface * scale) / american
        out["measured_at_pressure"] = v["measured_leakage"] * (v["pressure"] / v["test_pressure"]) ** 0.65
        out["test_use"] = v["measured_leakage"] / allowed
        if out["test_use"] > 1.0 + 1e-9:
            ctx.warn("test_failed", "The measured leakage is above the limit of the class.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Air leakage of ducts by class",
        version="1.0.0",
        summary="Air that a duct system may leak at a pressure by European class A to D or by the American leakage class, the share of the fan flow, and the class that a measured leakage meets.",
        keywords=(
            "duct leakage",
            "airtightness class",
            "leakage class",
            "ATC",
            "duct leakage test",
            "seal class",
            "风管漏风量",
            "密封等级",
            "漏风率",
            "漏风试验",
            "严密性",
        ),
        inputs=(
            Param("surface", "Surface of the ducts.", unit="m**2", symbol="A", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "pressure",
                "Mean static pressure in the ducts, above or below that of the room.",
                unit="Pa",
                symbol="p",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10000.0,
            ),
            Param(
                "european_class",
                "European class: A is ATC 5, B is ATC 4, C is ATC 3, D is ATC 2. Give this or leakage_class.",
                kind="choice",
                choices=("A", "B", "C", "D"),
                required=False,
            ),
            Param(
                "leakage_class",
                "American leakage class: cubic feet per minute from 100 square feet at 1 inch of water.",
                symbol="C_L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=200.0,
            ),
            Param(
                "system_flow",
                "Air flow of the fan.",
                unit="m**3/h",
                symbol="Q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "measured_leakage",
                "Leakage measured at test_pressure.",
                unit="m**3/h",
                symbol="Q_t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "test_pressure",
                "Pressure of the leakage test.",
                unit="Pa",
                symbol="p_t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10000.0,
            ),
        ),
        outputs=(
            Output("leakage", "Leakage that the class allows at the pressure.", "m**3/h", "Q_L"),
            Output("specific_leakage", "The same per square metre.", "L/(s*m**2)", "f"),
            Output("coefficient", "Leakage in L/(s·m²) at 1 Pa.", "1", "c"),
            Output("equal_leakage_class", "American leakage class with the same coefficient.", "1", "C_eq"),
            Output("share", "Leakage over the fan flow.", "1", "x"),
            Output("allowed_test_leakage", "Leakage that the class allows at the test pressure.", "m**3/h", "Q_a"),
            Output("measured_class", "American leakage class of the tested ducts.", "1", "C_t"),
            Output("measured_at_pressure", "Measured leakage brought to the pressure in use.", "m**3/h", "Q_m"),
            Output("test_use", "Measured over allowed leakage.", "1", "u"),
        ),
        formulas=(
            "f = c·p^0.65, c = 0.027, 0.009, 0.003 or 0.001",
            "c = 0.0508·C_L/249.1^0.65",
            "Q_L = f·A, x = Q_L/Q",
            "Q_m = Q_t·(p/p_t)^0.65, u = Q_t/(c·p_t^0.65·A)",
        ),
        assumptions=(
            "The leakage grows with the pressure to the power 0.65.",
            "All of the surface sees the mean pressure entered.",
        ),
        limitations=(
            "The class covers ducts; air handling units, dampers and terminal units leak on top of it.",
            "The largest pressure allowed for a class is set by the product standards for ducts.",
            "How much of the duct surface must be tested is a matter of the contract or the building code.",
        ),
        sources=(
            DUCT_LEAKAGE,
            LEAKAGE_US,
        ),
        related=(
            "mechanical/Q-6105",
            "mechanical/Q-6104",
            "mechanical/F-9308",
        ),
        formula=_formula,
    )
)
