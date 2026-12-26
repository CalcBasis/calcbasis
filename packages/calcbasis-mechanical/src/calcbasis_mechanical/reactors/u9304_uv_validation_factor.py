"""mechanical/U-9304 — validated dose of a UV reactor."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import nonnegative, one_of, positive
from ._treatment import UV_MANUAL

CALC_ID = "mechanical/U-9304"


STUDENT = {
    3: 3.18, 4: 2.78, 5: 2.57, 6: 2.45, 7: 2.36, 8: 2.31, 9: 2.26, 10: 2.23, 11: 2.20, 12: 2.18, 13: 2.16, 14: 2.14,
    15: 2.13, 16: 2.12, 17: 2.11, 18: 2.10, 19: 2.09, 20: 2.09, 21: 2.08, 22: 2.07, 23: 2.07, 24: 2.06, 25: 2.06,
    26: 2.06, 27: 2.05, 28: 2.05, 29: 2.05,
}  # fmt: skip


def _formula(v, ctx):
    red = v["red"]
    if one_of(CALC_ID, v, ("standard_deviation", "fit_uncertainty")) == "standard_deviation":
        test = STUDENT.get(int(v["replicates"]), 2.04) * v["standard_deviation"] / red
    else:
        test = v["fit_uncertainty"]
    square = test**2
    for name, limit in (("sensor_uncertainty", 0.10), ("dose_response_uncertainty", 0.30)):
        if v[name] > limit:
            square += v[name] ** 2
    total = math.sqrt(square)
    factor = v["bias"] * (1.0 + total)
    out = {"validated_dose": red / factor, "validation_factor": factor, "uncertainty": total, "test_uncertainty": test}
    if v["required_dose"] is not None:
        out |= {"red_needed": v["required_dose"] * factor, "dose_margin": red / factor / v["required_dose"]}
        if out["dose_margin"] < 1.0:
            ctx.warn("dose_short", "The validated dose is below the required one.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Validated dose of a UV reactor: validation factor",
        version="1.0.0",
        summary=(
            "Dose that a UV reactor may be credited with after a biodosimetry test, from the reduction equivalent "
            "dose, the bias factor and the uncertainties of the test, as in the EPA manual."
        ),
        keywords=(
            "UV reactor validation",
            "validation factor",
            "RED bias",
            "reduction equivalent dose",
            "UV disinfection dose",
            "biodosimetry",
            "紫外消毒",
            "验证剂量",
            "验证系数",
            "生物验定剂量",
            "紫外反应器",
        ),
        inputs=(
            positive("red", "Reduction equivalent dose of the test (RED).", "mJ/cm**2", "D_R"),
            Param(
                "bias",
                "Bias factor of the RED, from the tables of the manual by organism, UV transmittance and sensitivity.",
                unit="1",
                symbol="B_R",
                hard_min=1.0,
                hard_max=20.0,
            ),
            nonnegative(
                "standard_deviation",
                "Standard deviation of the RED of the repeated samples, for the setpoint method.",
                "mJ/cm**2",
                "s_R",
                required=False,
            ),
            Param(
                "replicates",
                "Repeated samples behind the standard deviation.",
                unit="1",
                symbol="n_r",
                hard_min=3.0,
                hard_max=1000.0,
                whole=True,
                required=False,
                default=3.0,
                default_reason="least number of the manual",
            ),
            nonnegative(
                "fit_uncertainty",
                "Uncertainty of the fitted dose equation, for the calculated dose method, as a share.",
                "1",
                "u_I",
                required=False,
            ),
            nonnegative(
                "sensor_uncertainty",
                "Uncertainty of the UV sensors, as a share.",
                "1",
                "u_S",
                required=False,
                default=0.0,
                default_reason="within 10 %, which the manual lets pass",
            ),
            nonnegative(
                "dose_response_uncertainty",
                "Uncertainty of the dose-response curve of the organism, as a share.",
                "1",
                "u_D",
                required=False,
                default=0.0,
                default_reason="within 30 %, which the manual lets pass",
            ),
            positive("required_dose", "Dose required for the credit wanted.", "mJ/cm**2", "D_q", required=False),
        ),
        outputs=(
            Output("validated_dose", "Validated dose.", "mJ/cm**2", "D_V"),
            Output("validation_factor", "Validation factor.", "1", "f_V"),
            Output("uncertainty", "Uncertainty of the validation.", "1", "u_V"),
            Output("test_uncertainty", "Part of it from the repeated samples or the fit.", "1", "u_T"),
            Output(
                "red_needed", "RED that the test must show for the required dose with these factors.", "mJ/cm**2", "D_n"
            ),
            Output("dose_margin", "Validated over required dose.", "1", "f_D"),
        ),
        formulas=(
            "D_V = D_R/f_V, f_V = B_R·(1 + u_V)",
            "u_V = √(u_T² + u_S² [if u_S > 0.10] + u_D² [if u_D > 0.30])",
            (
                "u_T = t_s·s_R/D_R (setpoint) or u_I (calculated dose), t_s: Student t as tabled in the manual, 3.18 "
                "for 3 samples"
            ),
            "D_n = D_q·f_V, f_D = D_V/D_q",
        ),
        assumptions=(
            (
                "Test with a challenge organism in the reactor and a dose-response curve measured at the same time, "
                "as the manual describes."
            ),
        ),
        limitations=(
            ("The bias factor must come from the tables of the manual for the lowest UV transmittance of the test."),
            "The credit also depends on flow, transmittance and lamp state staying within the tested range.",
            "Rules of the United States; other countries have their own procedures.",
        ),
        sources=(UV_MANUAL,),
        related=(
            "mechanical/U-9302",
            "mechanical/U-9305",
            "mechanical/U-9306",
        ),
        formula=_formula,
    )
)
