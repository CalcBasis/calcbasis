"""mechanical/C-5001 — Modulus of subgrade reaction from a plate load test (JGJ 6, UFC 3-220-20)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._bearing import ufc_mechanics
from ._gb import jgj6, positive
from ._raft import SPRINGS, is9214

CALC_ID = "mechanical/C-5001"
SCOPE = "For soil that is alike down to the depth that the footing reaches. A small plate feels only the soil just below it."


def _formula(v, ctx):
    rule, b, plate = v["rule"], v["width"], v["plate_width"]
    measured = v["pressure"] / 1000.0 / (v["settlement"] / 1000.0)
    tested = measured * v["wetting_factor"]
    by_width = by_shape = 1.0
    if rule == "plate_only":
        if b is not None or v["length"] is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: plate_only uses no width or length of a footing.",
                hint="Choose jgj6 or ufc to carry the result over to a footing.",
            )
    elif b is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: {rule} needs the width of the footing.",
            hint="Give width, and length for jgj6 on clay.",
        )
    elif b < plate:
        raise CalcError("out_of_scope", f"{CALC_ID}: the footing is narrower than the plate.", hint="width is in m.")
    elif rule == "jgj6":
        if v["soil"] is None or (v["soil"] == "clay" and v["length"] is None):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: jgj6 needs soil, and for clay also the length of the footing.",
                hint="soil is clay or sand.",
            )
        if abs(plate - 0.3) > 1e-6:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the formulas of JGJ 6 hold for a round plate of 0.30 m.",
                hint="For another plate use ufc.",
            )
        if v["soil"] == "clay":
            length = v["length"]
            if length < b:
                raise CalcError(
                    "invalid_value", f"{CALC_ID}: length must not be below width.", hint="width is the short side."
                )
            by_width = 0.3 / b
            by_shape = (2.0 * length + b) / (3.0 * length)
        else:
            by_width = ((b + 0.3) / (2.0 * b)) ** 2
    else:
        by_width = (plate / b) ** v["exponent"]
        if b > 1.524 * (1.0 + 1e-9):
            ctx.warn(
                "footing_too_wide",
                "UFC 3-220-20 carries a plate test over only to footings up to 5 ft (1.52 m) wide. Use the settlement of the footing instead: mechanical/C-5003.",
            )
    return {
        "subgrade_modulus": tested * by_width * by_shape,
        "plate_modulus": tested,
        "measured_modulus": measured,
        "width_factor": by_width,
        "shape_factor": by_shape,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Modulus of subgrade reaction from a plate load test (JGJ 6, UFC 3-220-20)",
        version="1.0.0",
        summary="Modulus of subgrade reaction from a plate load test, carried over to the size and shape of the footing to JGJ 6-2011, Appendix A, or to UFC 3-220-20, with the correction for a soil that gets wetter later.",
        keywords=(
            "modulus of subgrade reaction",
            "coefficient of subgrade reaction",
            "plate load test",
            "size correction",
            "Winkler foundation",
            "bedding modulus",
            "基床系数",
            "载荷试验",
            "基准基床系数",
            "尺寸修正",
            "形状修正",
            "文克勒地基",
            "JGJ 6",
        ),
        inputs=(
            Param(
                "rule",
                "jgj6: formulas of JGJ 6 for a plate of 0.30 m. ufc: power law of UFC 3-220-20. plate_only: the value of the plate itself.",
                kind="choice",
                choices=("jgj6", "ufc", "plate_only"),
            ),
            positive(
                "pressure",
                "Pressure on the plate: the end of the straight part of the curve, or half of the largest pressure if there is none.",
                "kPa",
                "p",
            ),
            positive("settlement", "Settlement of the plate at this pressure.", "mm", "s"),
            Param("soil", "Kind of soil, for jgj6.", kind="choice", choices=("clay", "sand"), required=False),
            positive("width", "Width of the footing.", "m", "b", False),
            positive("length", "Length of the footing.", "m", "l", False),
            positive(
                "plate_width",
                "Width or diameter of the plate.",
                "m",
                "B_p",
                False,
                default=0.3,
                default_reason="the standard plate of 0.30 m",
            ),
            Param(
                "exponent",
                "Exponent for ufc.",
                unit="1",
                symbol="n",
                default=0.6,
                default_reason="middle of the range 0.5 to 0.7 of UFC 3-220-20",
                hard_min=0.5,
                hard_max=0.7,
            ),
            Param(
                "wetting_factor",
                "Compression of a sample as found over that of a soaked sample, for soil that gets wetter later.",
                unit="1",
                symbol="d/d_s",
                default=1.0,
                default_reason="the soil was as wet in the test as it will ever be",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("subgrade_modulus", "Modulus of subgrade reaction for the footing.", "MPa/m", "k_s"),
            Output("plate_modulus", "Modulus for the plate, after the correction for wetting.", "MPa/m", "K_v"),
            Output("measured_modulus", "Pressure over settlement of the plate.", "MPa/m", "K_u"),
            Output("width_factor", "Factor for the width of the footing.", "1", "ψ_b"),
            Output("shape_factor", "Factor for the shape of the footing.", "1", "ψ_l"),
        ),
        formulas=(
            "K_u = p/s, K_v = K_u·(d/d_s)",
            "k_s = ψ_b·ψ_l·K_v",
            "jgj6, clay: ψ_b = 0.30/b, ψ_l = (2·l + b)/(3·l)",
            "jgj6, sand: ψ_b = ((b + 0.30)/(2·b))², ψ_l = 1",
            "ufc: ψ_b = (B_p/b)^n, n = 0.5 to 0.7",
            "plate_only: ψ_b = ψ_l = 1",
        ),
        assumptions=(SPRINGS,),
        limitations=(
            SCOPE,
            "JGJ 6 asks for at least three tests at the level of the base.",
            "Settlement that comes with time, as in clay under a lasting load, is not in the test. It makes the modulus smaller.",
            "For pavements IS 9214 uses a plate of 0.75 m and reads its corrections for bending and size of the plate from charts, which are not included.",
        ),
        sources=(
            jgj6("Appendix A, A.0.7", "Modulus from the test and its change with width and shape."),
            ufc_mechanics("5-4.5.1", "Power law for the width of the footing."),
            is9214("5.1.4 and Appendix D", "Correction for wetting."),
        ),
        related=(
            "mechanical/C-5002",
            "mechanical/C-5003",
            "mechanical/C-5004",
            "mechanical/G-3610",
        ),
        formula=_formula,
    )
)
