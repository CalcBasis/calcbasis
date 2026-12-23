"""mechanical/T-1002 — alarm and fill levels against overfilling (API RP 2350, Appendix A)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import plan_area, positive

CALC_ID = "mechanical/T-1002"
API2350 = Source(
    title="API Recommended Practice 2350, Overfill Protection for Storage Tanks in Petroleum Facilities, 3rd edition, January 2005",
    publisher="American Petroleum Institute",
    license_status="method_cited",
    year=2005,
    section="A.2 to A.4 and Figure A-4",
    url="https://law.resource.org/pub/us/cfr/ibr/002/api.2350.2005.pdf",
    note="Level steps from the response time and the largest flow. Read in the copy that US federal regulations incorporate by reference (49 CFR 195).",
)


def _formula(v, ctx):
    rise = v["safety_factor"] * v["fill_rate"] / plan_area(v["diameter"]) / 60.0  # m for each minute
    first = v["response_time"]
    second = first if v["high_time"] is None else v["high_time"]
    third = first if v["normal_time"] is None else v["normal_time"]
    if second < first * (1.0 - 1e-9):
        ctx.warn("high_alarm_too_late", "The high alarm should come at least as long before the high-high alarm.")
    top = v["overfill_level"]
    high_high = top - rise * first
    high = high_high - (rise * second if v["stages"] == "two" else 0.0)
    normal = high - rise * third
    if normal <= v["low_level"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the tank fills so fast that no working volume is left.",
            hint="Lower the fill rate, shorten the response time, or check the units of fill_rate.",
        )
    area = plan_area(v["diameter"])
    result = {
        "high_high_level": high_high,
        "normal_level": normal,
        "rise_rate": rise * 60.0,
        "response_height": rise * first,
        "working_volume": area * (normal - v["low_level"]),
        "lost_volume": area * (top - normal),
    }
    if v["stages"] == "two":
        result["high_level"] = high
    return result


register(
    Calculation(
        id=CALC_ID,
        name="API 2350 alarm and fill levels of a storage tank",
        version="1.0.0",
        summary="Levels for the high-high alarm, the high alarm and the normal end of filling, so that there is time to stop the flow before a storage tank runs over, by API RP 2350.",
        keywords=(
            "API 2350 overfill protection",
            "tank high level alarm setting",
            "high-high level tank",
            "safe fill level",
            "tank overfill response time",
            "储罐液位报警设定",
            "高高液位",
            "防溢液位",
        ),
        inputs=(
            positive("diameter", "Inside diameter of the tank.", "m", "D"),
            positive(
                "overfill_level",
                "Level at which the tank spills or the floating roof touches something.",
                "m",
                "H_o",
            ),
            positive("fill_rate", "Largest flow into the tank.", "m**3/hour", "Q"),
            positive(
                "response_time",
                "Time from the high-high alarm until the flow has fully stopped.",
                "min",
                "T_1",
            ),
            Param(
                "stages",
                "Alarm system: one (high-high only) or two (high and high-high).",
                kind="choice",
                choices=("one", "two"),
                default="two",
                default_reason="high and high-high alarm",
            ),
            positive(
                "high_time",
                "Time between the high and the high-high alarm. As response_time if not given.",
                "min",
                "T_2",
                required=False,
            ),
            positive(
                "normal_time",
                "Time between the normal fill level and the first alarm. As response_time if not given.",
                "min",
                "T_3",
                required=False,
            ),
            Param(
                "safety_factor",
                "Safety factor on the volume that flows in.",
                unit="1",
                symbol="f",
                default=1.0,
                default_reason="API 2350 leaves the factor to the operator",
                hard_min=1.0,
                hard_max=5.0,
            ),
            Param(
                "low_level",
                "Lowest working level: pump suction or floating roof on its legs.",
                unit="m",
                symbol="H_l",
                default=0.0,
                default_reason="the tank is emptied to the bottom",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("high_high_level", "Level of the high-high alarm (safe fill level).", "m", "H_hh"),
            Output("high_level", "Level of the high alarm.", "m", "H_h"),
            Output("normal_level", "Level at which filling normally ends.", "m", "H_n"),
            Output("rise_rate", "Speed of the rising liquid.", "m/hour", "v"),
            Output("response_height", "Rise during the response time.", "m", "h_1"),
            Output("working_volume", "Volume between lowest and normal level.", "m**3", "V_w"),
            Output("lost_volume", "Volume kept free above the normal level.", "m**3", "V_f"),
        ),
        formulas=(
            "v = f·Q/(π/4·D²), h_i = v·T_i",
            "H_hh = H_o − h_1, H_h = H_hh − h_2, H_n = H_h − h_3; with one alarm H_n = H_hh − h_3",
            "V_w = π/4·D²·(H_n − H_l), V_f = π/4·D²·(H_o − H_n)",
        ),
        assumptions=("The flow stays at its largest value until it stops.",),
        limitations=(
            "Follows the 3rd edition of API RP 2350 (2005). Later editions were not read and set levels in another way, with tank categories; compare with the edition that applies to your tank.",
            "The response time has to come from a test or an honest count: people on their way, valves closing, a ship or pipeline that stops slowly.",
            "The shell strength, earthquake waves and foam lines can ask for a lower level.",
            "API 2350 shows 5 to 10 minutes for each step only as an example.",
        ),
        sources=(API2350,),
        related=("mechanical/T-1001", "mechanical/T-6009", "mechanical/T-4201"),
        formula=_formula,
    )
)
