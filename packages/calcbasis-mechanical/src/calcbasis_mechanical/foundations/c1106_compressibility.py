"""mechanical/C-1106 — Compression modulus and compressibility class from an oedometer test (GB 50007)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._gb import SCOPE, gb50007, gec5, positive

CALC_ID = "mechanical/C-1106"


def _formula(v, ctx):
    e1, e2, p1, p2 = v["void_ratio_1"], v["void_ratio_2"], v["pressure_1"], v["pressure_2"]
    if p2 <= p1 or e2 >= e1:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: pressure_2 must be above pressure_1, and the void ratio must get smaller.",
            hint="Take two points of the loading curve, not of the unloading curve.",
        )
    e0 = e1 if v["natural_void_ratio"] is None else v["natural_void_ratio"]
    if e0 < e1:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the natural void ratio cannot be below the void ratio under load.",
            hint="natural_void_ratio is the value before the test starts.",
        )
    a = 1000.0 * (e1 - e2) / (p2 - p1)
    result = {
        "compressibility": a,
        "compression_modulus": (1.0 + e0) / a,
        "volume_compressibility": a / (1.0 + e0),
        "used_void_ratio": e0,
    }
    if abs(p1 - 100.0) < 1e-6 and abs(p2 - 200.0) < 1e-6:
        result["compressibility_class"] = 1.0 if a < 0.1 else 2.0 if a < 0.5 else 3.0
    else:
        ctx.warn("no_class", "The code sorts soils by the step from 100 to 200 kPa only, so there is no class here.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Compression modulus and compressibility class from an oedometer test (GB 50007)",
        version="1.0.0",
        summary="Coefficient of compressibility, compression modulus and class of a soil from the void ratios at two pressures of an oedometer test.",
        keywords=(
            "oedometer",
            "coefficient of compressibility",
            "compression modulus",
            "constrained modulus",
            "a1-2",
            "Es1-2",
            "压缩系数",
            "压缩模量",
            "压缩性",
            "GB 50007",
        ),
        inputs=(
            positive("void_ratio_1", "Void ratio at the lower pressure.", "1", "e_1"),
            positive("void_ratio_2", "Void ratio at the higher pressure.", "1", "e_2"),
            positive(
                "natural_void_ratio",
                "Void ratio before the test. Without it, the one at the lower pressure.",
                "1",
                "e_0",
                False,
            ),
            positive(
                "pressure_1",
                "Lower pressure.",
                "kPa",
                "p_1",
                False,
                default=100.0,
                default_reason="step for the class, GB 50007, 4.2.6",
            ),
            positive(
                "pressure_2",
                "Higher pressure.",
                "kPa",
                "p_2",
                False,
                default=200.0,
                default_reason="step for the class, GB 50007, 4.2.6",
            ),
        ),
        outputs=(
            Output(
                "compression_modulus",
                "Compression modulus: stress over strain without sideways movement.",
                "MPa",
                "E_s",
            ),
            Output("compressibility", "Coefficient of compressibility.", "1/MPa", "a"),
            Output("volume_compressibility", "Strain per unit of stress.", "1/MPa", "m_v"),
            Output("compressibility_class", "Class: 1 low, 2 medium, 3 high.", "1", "K_a"),
            Output("used_void_ratio", "Void ratio that the strain refers to.", "1", "e_0u"),
        ),
        formulas=(
            "a = (e_1 − e_2)/(p_2 − p_1)",
            "E_s = (1 + e_0)/a, m_v = 1/E_s",
            "K_a for 100 to 200 kPa: low for a < 0.1, medium for a < 0.5, otherwise high",
        ),
        assumptions=(
            "The sample cannot move sideways, as in the test ring.",
            "Between the two pressures the curve counts as a straight line.",
        ),
        limitations=(
            SCOPE,
            "The modulus grows with the stress. For a settlement take the step from the weight of the soil to this weight plus the added stress.",
            "Disturbed samples give a modulus that is too low.",
        ),
        sources=(
            gb50007("4.2.5, 4.2.6 and 5.3.5", "Compressibility classes and the modulus for the real stress step."),
            gec5("5.4.2.2", "The constrained modulus is the stress over the strain, 1/m_v."),
        ),
        related=(
            "mechanical/C-3001",
            "mechanical/C-1108",
            "mechanical/C-3105",
        ),
        formula=_formula,
    )
)
