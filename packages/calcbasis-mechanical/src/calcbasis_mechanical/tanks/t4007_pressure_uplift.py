"""mechanical/T-4007 — uplift of a tank by internal pressure and the weight that has to hold it."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import DIAMETER, OTHER_EDITIONS, api650, optional_zero, plan_area, positive
from ._pressure import check_internal

CALC_ID = "mechanical/T-4007"


def _formula(v, ctx):
    p, area = v["internal_pressure"], plan_area(v["diameter"])
    check_internal(CALC_ID, p)
    uplift = p * area
    weight = v["shell_weight"] + v["roof_weight"] + v["framing_weight"]
    if uplift <= v["roof_weight"]:
        stage = 1.0
    elif uplift <= weight:
        stage = 2.0
    else:
        stage = 3.0
    result = {
        "stage": stage,
        "uplift": uplift,
        "total_weight": weight,
        "utilization": 100.0 * uplift / weight,
        "limit_pressure": weight / area,
        "roof_pressure": v["roof_weight"] / area,
    }
    if stage == 3.0:
        corroded = weight - v["corrosion_loss"]
        cases = [
            1.5 * uplift + v["wind_uplift"] - corroded,
            1.25 * 1.25 * uplift - weight,
        ]
        if v["failure_pressure"] is not None:
            cases.append(1.5 * v["failure_pressure"] * area - weight - v["liquid_weight"])
        else:
            ctx.warn("failure_case_missing", "Give failure_pressure to include the third case of F.7.5.")
        need = max(*cases, 0.0)
        result["design_case"], result["test_case"] = cases[0], cases[1]
        if len(cases) == 3:
            result["failure_case"] = cases[2]
        result["counterweight"] = need
        result["concrete_volume"] = need / 23.5
        ctx.warn("anchors_needed", "The pressure lifts shell and roof. Anchor the tank to a counterweight.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="API 650 pressure uplift and tank counterweight",
        version="1.0.0",
        summary=(
            "Whether gas pressure lifts the roof plates or the whole shell of a storage tank, which part of API 650 Appendix F then "
            "applies, and how heavy the foundation has to be if the tank needs anchors."
        ),
        keywords=(
            "internal pressure uplift tank",
            "tank counterweight ringwall",
            "Appendix F decision",
            "tank anchorage for pressure",
            "gas pressure lifts tank",
            "内压上拔",
            "储罐内压是否锚固",
            "储罐配重",
            "环墙配重",
        ),
        inputs=(
            DIAMETER,
            positive("internal_pressure", "Design internal pressure.", "kPa", "P"),
            positive("shell_weight", "Nominal weight of the shell.", "kN", "W_s"),
            positive("roof_weight", "Nominal weight of the roof plates.", "kN", "W_r"),
            optional_zero("framing_weight", "Weight of framing carried by shell or roof.", "kN", "W_f", "no framing"),
            optional_zero(
                "corrosion_loss",
                "Weight that corrosion takes off shell, roof and framing.",
                "kN",
                "W_CA",
                "no corrosion",
            ),
            optional_zero("wind_uplift", "Uplift at the shell from the design wind.", "kN", "U_w", "no wind"),
            positive(
                "failure_pressure",
                "Failure pressure of the roof joint, from mechanical/T-4006.",
                "kPa",
                "P_f",
                required=False,
            ),
            optional_zero(
                "liquid_weight",
                "Weight of the liquid above the inside part of the ringwall, for the case of failure.",
                "kN",
                "W_L",
                "no liquid counted",
            ),
        ),
        outputs=(
            Output(
                "stage",
                "1 = no more than the basic design, 2 = Appendix F.1 to F.6 without anchors, 3 = anchors and F.7.",
                "1",
                "k",
            ),
            Output("uplift", "Force of the pressure on the roof.", "kN", "U"),
            Output("total_weight", "Weight of shell, roof and framing.", "kN", "W"),
            Output("utilization", "Uplift over weight.", "percent", "η"),
            Output("roof_pressure", "Pressure that lifts the roof plates.", "kPa", "P_r"),
            Output("limit_pressure", "Pressure that lifts shell and roof.", "kPa", "P_W"),
            Output("counterweight", "Smallest weight that the anchors have to hold.", "kN", "W_C"),
            Output("design_case", "Net uplift with 1.5 times the design pressure and wind.", "kN", "U_1"),
            Output("test_case", "Net uplift with 1.25 times the test pressure.", "kN", "U_2"),
            Output("failure_case", "Net uplift with 1.5 times the failure pressure.", "kN", "U_3"),
            Output("concrete_volume", "Concrete with this weight, at 23.5 kN/m³.", "m**3", "V_C"),
        ),
        formulas=(
            "U = P·π·D²/4, W = W_s + W_r + W_f, η = U/W",
            "k = 1 for U ≤ W_r, 2 for U ≤ W, 3 above; P_r = 4·W_r/(π·D²), P_W = 4·W/(π·D²)",
            "U_1 = 1.5·U + U_w − (W − W_CA)",
            "U_2 = 1.25·1.25·U − W, the test pressure is 1.25·P",
            "U_3 = 1.5·P_f·π·D²/4 − W − W_L",
            "W_C = max(U_1, U_2, U_3, 0), V_C = W_C/23.5",
        ),
        assumptions=(
            "The weight of the empty tank is taken off the uplift; the rest has to hang on the anchors.",
            "Concrete in air, without buoyancy, soil or friction.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "Wind, earthquake and the anchor bolts need their own checks; see mechanical/T-5101 and mechanical/T-5103.",
            "Foundation below the water table loses part of its weight.",
        ),
        sources=(
            api650(
                "F.1.2, F.1.3, Figure F-1, F.7.5 and F.7.6",
                "Which rules apply, and the three cases of the counterweight.",
            ),
        ),
        related=("mechanical/T-4006", "mechanical/T-5103", "mechanical/T-2006"),
        formula=_formula,
    )
)
