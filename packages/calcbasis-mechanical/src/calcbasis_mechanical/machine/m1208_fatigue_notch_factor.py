"""mechanical/M-1208 — fatigue notch factor and notch sensitivity of steel after Neuber (NACA TN 2805)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-1208"
TN_2805 = Source(
    title="Kuhn, P.; Hardrath, H. F.: An Engineering Method for Estimating Notch-Size Effect in Fatigue Tests on Steel "
    "(NACA TN 2805)",
    publisher="National Advisory Committee for Aeronautics, 1952",
    license_status="public_domain",
    section="equation 1, figure 3, table I",
    url="https://ntrs.nasa.gov/api/citations/19930083528/downloads/19930083528.pdf",
    note="Neuber's technical factor with the constant A of the steel over its tensile strength. The curve of figure 3 (√A in "
    "in^½ over ksi) was read off at 17 points, to about ±0.002 in^½.",
)
# tensile strength in ksi -> √A in √inch, read from figure 3
CURVE = (
    (50.0, 0.130),
    (60.0, 0.106),
    (70.0, 0.0915),
    (80.0, 0.0812),
    (90.0, 0.072),
    (100.0, 0.064),
    (110.0, 0.057),
    (120.0, 0.0505),
    (130.0, 0.045),
    (142.0, 0.039),
    (150.0, 0.0355),
    (163.8, 0.029),
    (170.0, 0.027),
    (190.0, 0.0195),
    (210.0, 0.0135),
    (230.0, 0.009),
    (250.0, 0.005),
)
KSI, INCH = 6.894757293168361, 25.4


def neuber_constant(strength: float) -> float:
    """A in mm for a tensile strength in MPa; straight lines between the points of the curve."""
    x = strength / KSI
    i = max(k for k in range(len(CURVE) - 1) if k == 0 or CURVE[k][0] <= x)
    (x_1, y_1), (x_2, y_2) = CURVE[i], CURVE[i + 1]
    return (y_1 + (y_2 - y_1) * (x - x_1) / (x_2 - x_1)) ** 2 * INCH


def _formula(v, ctx):
    strength, constant = v["tensile_strength"], v["neuber_constant"]
    if (strength is None) == (constant is None):
        raise CalcError(
            "missing_input" if strength is None else "conflicting_inputs",
            f"{CALC_ID}: {'neither' if strength is None else 'both'} tensile_strength {'nor' if strength is None else 'and'} "
            "neuber_constant given.",
            hint="Give the tensile strength of the steel, or its constant A if you know it.",
        )
    if constant is None:
        constant = neuber_constant(strength)
    root = math.sqrt(constant / v["notch_radius"])
    flank = math.radians(v["flank_angle"])
    kt = v["stress_factor"]
    sensitivity = 1.0 / (1.0 + math.pi / (math.pi - flank) * root)
    kf = 1.0 + (kt - 1.0) * sensitivity
    out = {"notch_factor": kf, "notch_sensitivity": sensitivity, "constant_used": constant}
    if v["smooth_limit"] is not None:
        out["notched_limit"] = v["smooth_limit"] / kf
        if v["stress_amplitude"] is not None:
            out["fatigue_safety"] = out["notched_limit"] / v["stress_amplitude"]
            if out["fatigue_safety"] < 1.0:
                ctx.warn(
                    "above_limit", "The stress is above the fatigue limit of the notched part. Its life is limited."
                )
    elif v["stress_amplitude"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: stress_amplitude is given without smooth_limit.",
            hint="Give the fatigue limit of a smooth specimen too, or leave the stress out.",
        )
    if v["notch_radius"] < 0.25:
        ctx.warn(
            "very_sharp",
            "The radius is below 0.25 mm. Such notches act like small cracks and the formula was hardly tested there.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fatigue notch factor and notch sensitivity",
        version="1.0.0",
        summary="Fatigue notch factor Kf and notch sensitivity q of steel parts from the elastic stress concentration factor, the "
        "notch radius and the tensile strength, after Neuber.",
        keywords=(
            "notch sensitivity",
            "fatigue notch factor",
            "Kf",
            "Neuber constant",
            "fatigue stress concentration",
            "notch radius fatigue",
            "疲劳缺口系数",
            "缺口敏感系数",
            "缺口敏感度",
            "有效应力集中系数",
            "Neuber 常数",
        ),
        inputs=(
            Param(
                "stress_factor",
                "Elastic stress concentration factor of the notch.",
                symbol="K_t",
                hard_min=1.0,
                hard_max=20.0,
            ),
            positive("notch_radius", "Radius at the bottom of the notch.", "mm", "r"),
            Param(
                "tensile_strength",
                "Tensile strength of the steel.",
                unit="MPa",
                symbol="R_m",
                required=False,
                hard_min=345.0,
                hard_max=1720.0,
                range_reason="range of the curve for steel, 50 to 250 ksi",
            ),
            optional("neuber_constant", "Constant A of the material, instead of the tensile strength.", "mm", "A"),
            Param(
                "flank_angle",
                "Angle between the two flanks of a V-notch. Zero for grooves with parallel flanks, fillets and holes.",
                unit="deg",
                symbol="ω",
                default=0.0,
                default_reason="hole, fillet or U-groove",
                hard_min=0.0,
                hard_max=150.0,
            ),
            optional("smooth_limit", "Fatigue limit of a smooth part of the same size and surface.", "MPa", "σ_e"),
            optional("stress_amplitude", "Nominal stress amplitude in the notched section.", "MPa", "σ_a"),
        ),
        outputs=(
            Output("notch_factor", "Fatigue notch factor.", "1", "K_f"),
            Output("notch_sensitivity", "Notch sensitivity.", "1", "q"),
            Output("constant_used", "Neuber's constant of the material.", "mm", "A_u"),
            Output("notched_limit", "Fatigue limit as nominal stress in the notched section.", "MPa", "σ_e,n"),
            Output("fatigue_safety", "Notched fatigue limit over stress amplitude.", "1", "S_D"),
        ),
        formulas=(
            "K_f = 1 + (K_t − 1)/[1 + π/(π − ω)·√(A/r)]",
            "q = (K_f − 1)/(K_t − 1)",
            "A from R_m by the curve of figure 3 (steel)",
            "σ_e,n = σ_e/K_f, S_D = σ_e,n/σ_a",
        ),
        assumptions=(
            "Steel at room temperature, fully reversed stress, long lives near the fatigue limit.",
            "K_t and the stress amplitude go with the same nominal stress, that of the net section.",
        ),
        limitations=(
            "The authors expect about 20 % scatter between formula and tests.",
            "For aluminium and cast iron enter the constant A of the material; the curve holds for steel only.",
            "Surface finish, size and mean stress have to be covered in the fatigue limit of the smooth part.",
        ),
        sources=(TN_2805,),
        related=("mechanical/M-1204", "mechanical/M-2007", "mechanical/M-1212"),
        formula=_formula,
    )
)
