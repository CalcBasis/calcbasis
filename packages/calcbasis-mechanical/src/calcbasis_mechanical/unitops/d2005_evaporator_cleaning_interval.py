"""mechanical/D-2005 — best time between two cleanings of an evaporator that scales."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import SCALING, positive

CALC_ID = "mechanical/D-2005"


def _formula(v, ctx):
    clean, fouled = v["clean_coefficient"], v["fouled_coefficient"]
    if fouled >= clean:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the coefficient after the test period must be lower than the clean one.",
            hint="Without scaling there is no reason to clean.",
        )
    a = 1.0 / clean**2
    b = (1.0 / fouled**2 - a) / v["test_time"]
    down = v["cleaning_time"]

    def mean(hours: float) -> float:
        """Mean coefficient over the cycle, cleaning included."""
        return 2.0 * hours / (math.sqrt(a + b * hours) + math.sqrt(a)) / (hours + down)

    best = down + 2.0 * math.sqrt(a * down / b)
    out = {
        "scaling_constant": b * 1e6,
        "best_operating_time": best,
        "end_coefficient": 1.0 / math.sqrt(a + b * best),
        "mean_coefficient": mean(best),
        "capacity_share": mean(best) / clean,
        "cycles_per_year": v["hours_per_year"] / (best + down),
    }
    if v["operating_time"] is not None:
        out["present_mean_coefficient"] = mean(v["operating_time"])
        out["present_share_of_best"] = mean(v["operating_time"]) / mean(best)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Best cleaning interval of an evaporator that scales",
        version="1.0.0",
        summary=(
            "Operating time between two cleanings that gives the most evaporation over the year, when scale "
            "lowers the heat transfer coefficient as the square root law describes, with the mean coefficient "
            "over the cycle."
        ),
        keywords=(
            "evaporator scaling",
            "cleaning interval",
            "optimum cycle time",
            "fouling evaporator",
            "boil out",
            "heat transfer coefficient decline",
            "蒸发器结垢",
            "清洗周期",
            "最佳清洗间隔",
            "除垢周期",
            "传热系数下降",
        ),
        inputs=(
            positive(
                "clean_coefficient", "Overall heat transfer coefficient just after cleaning.", "W/(m**2*K)", "U_0"
            ),
            positive(
                "fouled_coefficient", "Overall heat transfer coefficient after the test period.", "W/(m**2*K)", "U_t"
            ),
            positive("test_time", "Hours of operation between the two measurements.", "hour", "t_t"),
            positive(
                "cleaning_time", "Hours without production for one cleaning, with emptying and filling.", "hour", "t_c"
            ),
            positive(
                "operating_time",
                "Present hours of operation between cleanings, to compare.",
                "hour",
                "t_p",
                required=False,
            ),
            positive(
                "hours_per_year",
                "Hours available per year for operation and cleaning.",
                "hour",
                "H_y",
                required=False,
                default=8000.0,
                default_reason="a plant that runs all year",
            ),
        ),
        outputs=(
            Output(
                "best_operating_time", "Operating time between cleanings with the greatest production.", "hour", "t_o"
            ),
            Output(
                "mean_coefficient", "Mean coefficient over the best cycle, with the cleaning time.", "W/(m**2*K)", "U_m"
            ),
            Output("end_coefficient", "Coefficient at the end of the best operating time.", "W/(m**2*K)", "U_e"),
            Output(
                "capacity_share", "Production over that of a surface that is always clean and never stops.", "1", "y_c"
            ),
            Output("scaling_constant", "Growth of 1/U² per hour, times 10⁶.", "1", "b"),
            Output("cycles_per_year", "Cleanings per year.", "1", "n_y"),
            Output("present_mean_coefficient", "Mean coefficient over the present cycle.", "W/(m**2*K)", "U_p"),
            Output("present_share_of_best", "Present production over the best one.", "1", "y_p"),
        ),
        formulas=(
            "b = 10⁶·(1/U_t² − 1/U_0²)/t_t",
            "t_o = t_c + 2·√(10⁶·t_c/(b·U_0²))",
            "U_e = 1/√(1/U_0² + b·t_o/10⁶)",
            "U(t) = 2·t/[(√(1/U_0² + b·t/10⁶) + 1/U_0)·(t + t_c)]",
            "U_m = U(t_o), U_p = U(t_p)",
            "y_c = U_m/U_0, y_p = U_p/U_m",
            "n_y = H_y/(t_o + t_c)",
        ),
        assumptions=(
            (
                "The temperature difference stays the same, and the scale grows in proportion to the heat that "
                "has passed, so that 1/U² rises in a straight line with time."
            ),
            ("Cleaning brings the surface back to its first state."),
        ),
        limitations=(
            ("The result gives the most production, not the least cost: with spare capacity longer runs are cheaper."),
            (
                "Fouling that levels off, or that starts after a delay, follows another law. Compare a third "
                "measurement."
            ),
        ),
        sources=(SCALING,),
        related=(
            "mechanical/D-2001",
            "mechanical/D-2106",
        ),
        formula=_formula,
    )
)
