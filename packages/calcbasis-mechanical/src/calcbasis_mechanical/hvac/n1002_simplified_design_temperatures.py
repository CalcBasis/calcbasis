"""mechanical/N-1002 — outdoor design temperatures from monthly values."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50019_SIMPLIFIED

CALC_ID = "mechanical/N-1002"


def _formula(v, ctx):
    cold, lowest = v["coldest_month_mean"], v["lowest_daily_mean"]
    hot, extreme = v["hottest_month_mean"], v["extreme_maximum"]
    if lowest > cold:
        ctx.warn(
            "lowest_above_month",
            "The lowest daily mean is above the mean of the coldest month, which no real record does.",
        )
    if extreme < hot:
        ctx.warn(
            "extreme_below_month",
            "The highest temperature is below the mean of the hottest month, which no real record does.",
        )
    out = {
        "heating_temperature": 0.57 * cold + 0.43 * lowest,
        "winter_ac_temperature": 0.30 * cold + 0.70 * lowest,
        "summer_ventilation_temperature": 0.71 * hot + 0.29 * extreme,
        "summer_dry_bulb": 0.47 * hot + 0.53 * extreme,
        "summer_daily_mean": 0.80 * hot + 0.20 * extreme,
    }
    wet_month, wet_extreme = v["wet_bulb_month"], v["wet_bulb_extreme"]
    if wet_month is not None and wet_extreme is not None:
        weight = {"north": 0.72, "central": 0.75, "south": 0.80}[v["region"]]
        out["summer_wet_bulb"] = weight * wet_month + (1.0 - weight) * wet_extreme
    elif wet_month is not None or wet_extreme is not None:
        ctx.warn(
            "wet_bulb_incomplete",
            "The design wet bulb needs both wet bulb values, so it is left out.",
        )
    for key in list(out):
        out[key.replace("_temperature", "") + "_rounded" if key.endswith("_temperature") else key + "_rounded"] = round(
            out[key]
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name=(
            "Outdoor design temperatures worked out the simplified way from monthly and extreme values (GB 50019 "
            "annex B)"
        ),
        version="1.0.0",
        summary=(
            "Outdoor design temperatures of a place whose weather record is too short or too coarse for the usual "
            "ranking, after annex B of GB 50019: each design temperature is a weighted mean of a monthly mean and "
            "an extreme value of the station, and the standard has every one of them rounded to a whole degree."
        ),
        keywords=(
            "outdoor design temperature",
            "simplified statistics of design temperature",
            "heating outdoor temperature",
            "summer air conditioning outdoor temperature",
            "design wet bulb temperature",
            "室外计算温度简化统计",
            "供暖室外计算温度",
            "夏季空调室外计算干球温度",
            "夏季空调室外计算湿球温度",
            "室外计算参数",
        ),
        inputs=(
            Param(
                "coldest_month_mean",
                "Mean temperature of the coldest month over the whole record.",
                unit="degC",
                symbol="t_lp",
                hard_min=-60.0,
                hard_max=30.0,
            ),
            Param(
                "lowest_daily_mean",
                "Lowest daily mean temperature of the whole record.",
                unit="degC",
                symbol="t_pmin",
                hard_min=-70.0,
                hard_max=30.0,
            ),
            Param(
                "hottest_month_mean",
                "Mean temperature of the hottest month over the whole record.",
                unit="degC",
                symbol="t_rp",
                hard_min=-10.0,
                hard_max=45.0,
            ),
            Param(
                "extreme_maximum",
                "Highest temperature ever measured at the station.",
                unit="degC",
                symbol="t_max",
                hard_min=0.0,
                hard_max=60.0,
            ),
            Param(
                "wet_bulb_month",
                "Wet bulb temperature that goes with the mean temperature and the mean humidity of the hottest month. Read it off a psychrometric chart drawn for the local pressure. Leave it and the one below out not to work the design wet bulb out.",
                unit="degC",
                symbol="t_srp",
                hard_min=-10.0,
                hard_max=40.0,
                required=False,
            ),
            Param(
                "wet_bulb_extreme",
                "Wet bulb temperature that goes with the highest temperature and the mean humidity of the hottest month.",
                unit="degC",
                symbol="t_smax",
                hard_min=-10.0,
                hard_max=45.0,
                required=False,
            ),
            Param(
                "region",
                "Part of the country the station is in, which sets the weights of the design wet bulb in clause B.0.5.",
                kind="choice",
                choices=["north", "central", "south"],
                default="central",
                default_reason="the middle of the three, which the standard writes as the central region",
            ),
        ),
        outputs=(
            Output("heating_temperature", "Outdoor design temperature for heating.", "degC", "t_wn"),
            Output("heating_rounded", "The same, rounded to the whole degree the standard asks for.", "degC", "t_wnr"),
            Output("winter_ac_temperature", "Outdoor design temperature for winter air conditioning.", "degC", "t_wk"),
            Output("winter_ac_rounded", "The same, rounded.", "degC", "t_wkr"),
            Output(
                "summer_ventilation_temperature", "Outdoor design temperature for summer ventilation.", "degC", "t_wf"
            ),
            Output("summer_ventilation_rounded", "The same, rounded.", "degC", "t_wfr"),
            Output(
                "summer_dry_bulb", "Outdoor design dry bulb temperature for summer air conditioning.", "degC", "t_wg"
            ),
            Output("summer_dry_bulb_rounded", "The same, rounded.", "degC", "t_wgr"),
            Output(
                "summer_wet_bulb", "Outdoor design wet bulb temperature for summer air conditioning.", "degC", "t_ws"
            ),
            Output("summer_wet_bulb_rounded", "The same, rounded.", "degC", "t_wsr"),
            Output(
                "summer_daily_mean",
                "Outdoor design daily mean temperature for summer air conditioning.",
                "degC",
                "t_wp",
            ),
            Output("summer_daily_mean_rounded", "The same, rounded.", "degC", "t_wpr"),
        ),
        formulas=(
            "t_wn = 0.57·t_lp + 0.43·t_pmin",
            "t_wk = 0.30·t_lp + 0.70·t_pmin",
            "t_wf = 0.71·t_rp + 0.29·t_max",
            "t_wg = 0.47·t_rp + 0.53·t_max",
            "t_ws = 0.72, 0.75 or 0.80 of t_srp and the rest of t_smax",
            "t_wp = 0.80·t_rp + 0.20·t_max",
        ),
        assumptions=(
            (
                "The monthly means are over the whole record of the station, which clause 4.2.24 wants to be about "
                "thirty years."
            ),
            ("The weights of the annex stand for the shape of the Chinese climate, which is what they were fitted to."),
            "The wet bulb values are read off a chart drawn for the pressure of the place, as clause B.0.5 says.",
        ),
        limitations=(
            (
                "Clause 4.2.25 lets this annex be used only where the observations of the station are not enough for "
                "the ranking of clauses 4.2.1 to 4.2.24. Where the full record is there, rank it instead with "
                "mechanical/N-1003."
            ),
            (
                "The annex names three regions for the design wet bulb but does not draw their boundary on the page "
                "that was read, so the region has to be taken from the weather data book the design follows."
            ),
            ("The weights were fitted to Chinese stations. They should not be carried to a climate of another kind."),
            (
                "Each result is rounded to a whole degree, which can move it by half a degree against the value of "
                "the formula."
            ),
        ),
        sources=(GB_50019_SIMPLIFIED,),
        related=(
            "mechanical/N-1003",
            "mechanical/N-1001",
            "mechanical/N-2001",
            "mechanical/N-2101",
        ),
        formula=_formula,
    )
)
