"""mechanical/U-8001 — grades of severity and likelihood of a runaway."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import HEBEI, missing, nonnegative, positive

CALC_ID = "mechanical/U-8001"


def _formula(v, ctx):
    out = {}
    rise, time, heat = v["adiabatic_rise"], v["time_to_maximum"], v["decomposition_heat"]
    if rise is None and time is None and heat is None:
        raise missing(CALC_ID, "nothing to grade.", "Give adiabatic_rise, time_to_maximum or decomposition_heat.")
    if rise is not None:
        if rise >= 400.0:
            out["severity"] = 4
        elif rise >= 200.0:
            out["severity"] = 3
        else:
            out["severity"] = 1 if rise <= 50.0 and v["pressure_effect"] == "no" else 2
    if time is not None:
        out["likelihood"] = 1 if time >= 24.0 else 2 if time > 8.0 else 3 if time > 1.0 else 4
    if heat is not None:
        out["heat_grade"] = 1 if heat < 400.0 else 2 if heat <= 1200.0 else 3 if heat < 3000.0 else 4
    if max(out.values()) >= 3:
        ctx.warn("high_grade", "At least one grade is 3 or 4: further tests and safeguards are needed.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Grades for a runaway reaction: severity, likelihood and decomposition heat",
        version="1.0.0",
        summary=(
            "Grade 1 to 4 for the severity of a runaway by the adiabatic temperature rise, for its likelihood by "
            "the time to maximum rate, and for the heat of decomposition of a substance, after the Chinese "
            "assessment of fine chemical reactions."
        ),
        keywords=(
            "runaway severity",
            "likelihood runaway TMRad",
            "decomposition heat class",
            "reaction safety assessment China",
            "adiabatic temperature rise grade",
            "DB13/T 5617",
            "严重度",
            "可能性",
            "分解热",
            "反应安全风险评估",
            "绝热温升分级",
            "失控反应",
            "精细化工",
        ),
        inputs=(
            positive(
                "adiabatic_rise", "Adiabatic temperature rise of the runaway.", "delta_degC", "Δ t_ad", required=False
            ),
            Param(
                "pressure_effect",
                "Whether the runaway also builds up pressure.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="open vessel below the boiling point",
            ),
            positive(
                "time_to_maximum",
                "Time to the maximum rate under adiabatic conditions from the highest temperature of the wanted reaction (see U-8101).",
                "h",
                "θ_m",
                required=False,
            ),
            nonnegative(
                "decomposition_heat",
                "Heat of decomposition per mass of substance, from a test.",
                "J/g",
                "Q_d",
                required=False,
            ),
        ),
        outputs=(
            Output("severity", "Grade of the severity, 1 low to 4 very high.", "1", "S_e"),
            Output("likelihood", "Grade of the likelihood, 1 rare to 4 frequent.", "1", "L_i"),
            Output("heat_grade", "Grade of the decomposition heat, 1 low to 4 very high.", "1", "G_d"),
        ),
        formulas=(
            "S_e = 1: Δt_ad ≤ 50 K without pressure; 2: below 200 K; 3: 200 to below 400 K; 4: 400 K and more",
            "L_i = 1: θ_m ≥ 24 h; 2: above 8 h; 3: above 1 to 8 h; 4: 1 h and less",
            "G_d = 1: Q_d < 400 J/g; 2: 400 to 1200; 3: above 1200 to below 3000; 4: 3000 and more",
        ),
        assumptions=(
            (
                "A rise of up to 50 K with an effect on the pressure is put into grade 2, because grade 1 asks for no "
                "pressure effect."
            ),
        ),
        limitations=(
            (
                "The numbers are those of the local standard of Hebei, DB13/T 5617-2022. The national standard GB/T "
                "42300-2022 could not be read; compare with it before an official assessment."
            ),
            (
                "The combined risk level comes from a matrix that exists only as a picture in the source. It is not "
                "given here."
            ),
            "A safety assessment needs a specialist, measured data and the rules in force at the place.",
        ),
        sources=(HEBEI,),
        related=(
            "mechanical/U-8005",
            "mechanical/U-8002",
            "mechanical/U-8101",
        ),
        formula=_formula,
    )
)
