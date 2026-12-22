"""mechanical/T-4006 — highest design pressure and failure pressure of a tank roof joint."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import DIAMETER, OTHER_EDITIONS, api650, optional_zero, positive
from ._pressure import INTERNAL_LIMIT, ROOF_WEIGHT, check_internal

CALC_ID = "mechanical/T-4006"


def _formula(v, ctx):
    d, roof = v["diameter"], v["roof_weight"]
    if not 0.0 < v["roof_slope"] < 90.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the slope of the roof at the shell has to lie between 0° and 90°.",
            hint="A slope of 1:16 is 3.58°.",
        )
    joint = (
        v["joint_area"] * v["yield_strength"] * math.tan(math.radians(v["roof_slope"])) / (200.0 * d**2)
        + 1.27 * roof / d**2
    )
    failure = 1.6 * joint - 0.746 * roof / d**2
    limits = [joint]
    result = {"joint_pressure": joint, "failure_pressure": failure}
    if v["anchored"] == "yes":
        limits.append(math.inf)
    else:
        uplift = 0.849 * v["shell_weight"] / d**2 + 1.27 * roof / d**2 - 1.53 * v["wind_moment"] / d**3
        result["uplift_pressure"] = uplift
        limits.append(uplift)
        if uplift <= 0.0:
            ctx.warn("no_pressure", "The wind moment alone uses up the weight. Without anchors no pressure is allowed.")
    limits.append(0.8 * failure if v["frangible"] == "yes" else math.inf)
    limits.append(INTERNAL_LIMIT)
    allowed = max(min(limits), 0.0)
    result["allowable_pressure"] = allowed
    result["governing"] = 1.0 + limits.index(min(limits))
    result["test_pressure"] = 1.25 * allowed if v["anchored"] == "yes" else allowed
    if v["design_pressure"] is not None:
        check_internal(CALC_ID, v["design_pressure"])
        if allowed > 0.0:
            result["utilization"] = 100.0 * v["design_pressure"] / allowed
        if v["design_pressure"] > allowed * (1.0 + 1e-9):
            ctx.warn("pressure_too_high", f"The design pressure is above the allowed {allowed:.4g} kPa.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="API 650 maximum design pressure and roof failure pressure",
        version="1.0.0",
        summary=(
            "Highest gas pressure that a fixed-roof storage tank may be designed for, by the strength of the roof-to-shell joint, "
            "by uplift of the shell and by the margin to the failure pressure."
        ),
        keywords=(
            "maximum design internal pressure tank",
            "roof failure pressure",
            "Appendix F design pressure",
            "tank gas pressure limit",
            "frangible roof failure pressure",
            "储罐最大设计内压",
            "罐顶破坏压力",
            "储罐内压上限",
        ),
        inputs=(
            DIAMETER,
            positive("joint_area", "Area that resists the ring force, from mechanical/T-4003.", "mm**2", "A"),
            positive("yield_strength", "Smallest yield strength of the parts at the joint.", "MPa", "F_y"),
            Param("roof_slope", "Slope of the roof to the horizontal at the shell.", unit="deg", symbol="θ"),
            positive(
                "shell_weight", "Weight of the shell and of the framing it carries, without roof plates.", "kN", "D_LS"
            ),
            ROOF_WEIGHT,
            optional_zero("wind_moment", "Overturning moment of the wind.", "kN*m", "M_w", "no wind counted"),
            Param(
                "frangible",
                "The roof joint is frangible, so the design pressure keeps a margin to failure.",
                kind="choice",
                choices=("yes", "no"),
                default="no",
                default_reason="an ordinary roof joint",
            ),
            Param(
                "anchored",
                "The tank is anchored against uplift by pressure.",
                kind="choice",
                choices=("yes", "no"),
                default="no",
                default_reason="a self-anchored tank",
            ),
            positive("design_pressure", "Design pressure to check.", "kPa", "P_i", required=False),
        ),
        outputs=(
            Output("allowable_pressure", "Highest design pressure.", "kPa", "P_all"),
            Output("joint_pressure", "Highest pressure by the strength of the joint.", "kPa", "P"),
            Output("uplift_pressure", "Highest pressure by uplift of the shell.", "kPa", "P_max"),
            Output("failure_pressure", "Pressure at which the joint is expected to fail.", "kPa", "P_f"),
            Output("test_pressure", "Air pressure of the test for the highest design pressure.", "kPa", "P_t"),
            Output("governing", "1 = joint, 2 = uplift, 3 = margin to failure, 4 = 18 kPa.", "1", "k"),
            Output("utilization", "Design pressure over highest design pressure.", "percent", "η"),
        ),
        formulas=(
            "P = A·F_y·tan θ/(200·D²) + 1.27·D_LR/D², D in m, A in mm², F_y in MPa, weights in kN, P in kPa",
            "P_max = 0.849·D_LS/D² + 1.27·D_LR/D² − 1.53·M_w/D³, only without anchors",
            "P_f = 1.6·P − 0.746·D_LR/D²",
            "P_all = min(P, P_max, 0.8·P_f if frangible, 18 kPa), η = P_i/P_all",
            "P_t = P_all, with anchors 1.25·P_all",
        ),
        assumptions=("The joint fails when the ring area reaches its yield strength.",),
        limitations=(
            OTHER_EDITIONS,
            "The standard gives the margin of 0.8 to the failure pressure as a suggestion.",
            "The failure pressure is an estimate. Vents and relief valves need their own design.",
        ),
        sources=(api650("F.4, F.6 and F.7.6", "Formulas in SI units, with weights in N changed to kN."),),
        related=("mechanical/T-4003", "mechanical/T-4007", "mechanical/T-4005"),
        formula=_formula,
    )
)
