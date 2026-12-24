"""mechanical/R-1005 — Strength of concrete under stresses in two or three directions (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    SCOPE,
    gb50010,
)
from ._prestress import signed

CALC_ID = "mechanical/R-1005"


def _formula(v, ctx):
    press, pull = v["compressive_strength"], v["tensile_strength"]
    if pull >= press:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: tensile_strength must be below compressive_strength.",
            hint="Give both as positive numbers.",
        )
    rise = v["biaxial_factor"]
    shear = (rise - 1.0) / (2.0 * rise - 1.0)
    stresses = [v["stress_a"], v["stress_b"]] + ([] if v["stress_c"] is None else [v["stress_c"]])
    top, low = max(stresses), min(stresses)
    if top == low == 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: at least one stress must differ from zero.",
            hint="Compression is positive, tension negative.",
        )
    result = {"shear_parameter": shear}
    triaxial = v["stress_c"] is not None and v["stress_c"] != 0.0
    if triaxial and top <= 0.0:
        factor, zone = 0.9 * pull / -low, 5.0
    elif triaxial and low >= 0.0:
        middle = sorted(stresses)[1]
        side = low / top
        if side < 0.05 * (1.0 - 1e-9) and middle < 0.2 * top * (1.0 - 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the two smaller stresses are too small for the triaxial formula.",
                hint="Leave out stress_c and check the two larger stresses.",
            )
        gain = min(1.2 + 33.0 * side**1.8, 3.0)
        factor, zone = gain * press / top, 6.0
        result["triaxial_gain"] = gain
    elif triaxial:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: pull and push in three directions need the table of the code.",
            hint="Table C.4.3-1 of GB/T 50010 is not in this calculation.",
        )
    else:
        one, two = v["stress_a"], v["stress_b"]
        if low >= 0.0:
            size = math.sqrt(one**2 + two**2 - one * two) - shear * (one + two)
            factor, zone = (1.0 - shear) * press / size, 2.0
        elif top <= 0.0:
            factor, zone = pull / math.sqrt(one**2 + two**2 - 2.0 * v["poisson_ratio"] * one * two), 1.0
        else:
            factor, zone = 1.0 / (top / press - low / pull), 3.0
    if factor < 1.0 - 1e-9:
        ctx.warn("outside_the_envelope", "The stresses lie outside the strength of the concrete.")
    return {
        "utilization": 100.0 / factor,
        "load_factor": factor,
        "largest_strength": factor * top,
        "smallest_strength": factor * low,
        "zone": zone,
    } | result


register(
    Calculation(
        id=CALC_ID,
        name="Strength of concrete under stresses in two or three directions (GB/T 50010)",
        version="1.0.0",
        summary="Check of the principal stresses of concrete against the strength envelope for two directions, and against the triaxial strength for pull or push in all three, to GB/T 50010, C.4.",
        keywords=(
            "biaxial strength",
            "triaxial strength",
            "strength envelope",
            "principal stress",
            "multiaxial",
            "finite element check",
            "二轴强度",
            "三轴强度",
            "多轴强度准则",
            "主应力",
            "强度包络",
        ),
        inputs=(
            positive(
                "compressive_strength",
                "Compressive strength of the concrete in one direction: design, characteristic or mean value.",
                "MPa",
                "f_c,r",
            ),
            positive("tensile_strength", "Tensile strength of the same kind.", "MPa", "f_t,r"),
            signed("stress_a", "First principal stress, compression positive, tension negative.", "MPa", "σ_a"),
            signed("stress_b", "Second principal stress, compression positive, tension negative.", "MPa", "σ_b"),
            Param(
                "stress_c",
                "Third principal stress. Leave it out for plates and walls.",
                unit="MPa",
                symbol="σ_c",
                required=False,
            ),
            Param(
                "biaxial_factor",
                "Strength for equal pressure in two directions over the strength in one, 1.15 to 1.30.",
                unit="1",
                symbol="r",
                default=1.2,
                default_reason="C.2.6, without tests",
                hard_min=1.15,
                hard_max=1.3,
            ),
            Param(
                "poisson_ratio",
                "Poisson's ratio, 0.18 to 0.22.",
                unit="1",
                symbol="ν",
                default=0.2,
                default_reason="C.2.6",
                hard_min=0.18,
                hard_max=0.22,
            ),
        ),
        outputs=(
            Output("utilization", "Stresses over the strength along the same ratio of stresses.", "percent", "η"),
            Output("load_factor", "Factor by which all stresses may grow together.", "1", "λ"),
            Output(
                "largest_strength",
                "Strength in the direction of the largest stress, compression positive.",
                "MPa",
                "f_1",
            ),
            Output("smallest_strength", "Strength in the direction of the smallest stress.", "MPa", "f_3"),
            Output(
                "zone",
                "Part of the rule: 1 pull and pull, 2 push and push, 3 pull and push, 5 pull in three, 6 push in three directions.",
                "1",
                "L",
            ),
            Output("shear_parameter", "Parameter of the envelope.", "1", "α_s"),
            Output("triaxial_gain", "Strength for push in three directions over the strength in one.", "1", "k_3"),
        ),
        formulas=(
            "push and push: √(f_1² + f_2² − f_1·f_2) − α_s·(f_1 + f_2) = (1 − α_s)·f_c,r",
            "α_s = (r − 1)/(2·r − 1)",
            "pull and pull: f_1² + f_2² − 2·ν·f_1·f_2 = f_t,r²",
            "pull and push: push/f_c,r + pull/f_t,r = 1",
            "three times pull: f_3 = 0.9·f_t,r",
            "three times push: k_3 = 1.2 + 33·(σ_3/σ_1)^1.8 ≤ 3, f_1 = k_3·f_c,r",
            "λ = f/σ on the ray through the given stresses, η = 1/λ",
        ),
        assumptions=("All stresses grow in the same ratio until the concrete fails.",),
        limitations=(
            SCOPE,
            "In the triaxial formula σ_1 is the largest and σ_3 the smallest pressure. It comes from the commentary of C.4.3 and lies close to Table C.4.3-2, up to 5 % below it.",
            "With elastic stresses use the design strengths, see C.4.1.",
            "A plate that is pulled usually cracks and needs bars for the whole pull.",
        ),
        sources=(
            gb50010("C.4.2", "Envelope for two directions."),
            gb50010("C.4.3", "Three directions, with its commentary."),
            gb50010("C.2.6", "Parameter of the envelope."),
        ),
        related=(
            "mechanical/R-1001",
            "mechanical/R-1009",
        ),
        formula=_formula,
    )
)
