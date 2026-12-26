"""mechanical/L-2013 — wind speed for another averaging period, WMO guideline for tropical cyclones (2010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-2013"
SECONDS = {"3_s": 3, "1_min": 60, "2_min": 120, "3_min": 180, "10_min": 600, "1_h": 3600}
# gust factor G by reference period (s), for gust durations of 3, 60, 120, 180 and 600 s
FACTORS = {
    "in_land": {
        3600: (1.75, 1.28, 1.19, 1.15, 1.08),
        600: (1.66, 1.21, 1.12, 1.09, 1.00),
        180: (1.58, 1.15, 1.07, 1.00),
        120: (1.55, 1.13, 1.00),
        60: (1.49, 1.00),
    },
    "off_land": {
        3600: (1.60, 1.22, 1.15, 1.12, 1.06),
        600: (1.52, 1.16, 1.09, 1.06, 1.00),
        180: (1.44, 1.10, 1.04, 1.00),
        120: (1.42, 1.08, 1.00),
        60: (1.36, 1.00),
    },
    "off_sea": {
        3600: (1.45, 1.17, 1.11, 1.09, 1.05),
        600: (1.38, 1.11, 1.05, 1.03, 1.00),
        180: (1.31, 1.05, 1.00, 1.00),
        120: (1.28, 1.03, 1.00),
        60: (1.23, 1.00),
    },
    "at_sea": {
        3600: (1.30, 1.11, 1.07, 1.06, 1.03),
        600: (1.23, 1.05, 1.02, 1.00, 1.00),
        180: (1.17, 1.00, 1.00, 1.00),
        120: (1.15, 1.00, 1.00),
        60: (1.11, 1.00),
    },
}
DURATIONS = (3, 60, 120, 180, 600)


def _factor(exposure, gust, period, which):
    tau, long = SECONDS[gust], SECONDS[period]
    if tau == long:
        return 1.0
    if tau > long:
        raise CalcError(
            "conflicting_inputs",
            f"The {which} averaging time is longer than the period it is taken from.",
            hint="A gust is the highest short average within a longer period, such as 3_s in 10_min.",
        )
    return FACTORS[exposure][long][DURATIONS.index(tau)]


def _formula(v, ctx):
    known = _factor(v["exposure"], v["averaging_time"], v["reference_period"], "known")
    wanted = _factor(v["exposure"], v["wanted_averaging_time"], v["wanted_reference_period"], "wanted")
    mean = v["wind_speed"] / known
    if mean < 17.0:
        ctx.warn(
            "low_wind", "The factors are for the strong winds of tropical cyclones, with a mean of 17 m/s or more."
        )
    return {
        "converted_speed": mean * wanted,
        "conversion_factor": wanted / known,
        "mean_speed": mean,
        "gust_factor_known": known,
        "gust_factor_wanted": wanted,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Wind speed for another averaging period",
        version="1.0.0",
        summary="Converts a wind speed between averaging times of 3 seconds, 1, 2, 3 and 10 minutes and 1 hour with the gust factors of the World Meteorological Organization for tropical cyclones, for four surfaces from inland to open sea.",
        keywords=(
            "wind averaging time conversion",
            "gust factor averaging period",
            "3 second gust to 10 minute mean",
            "1 minute sustained wind to hourly mean",
            "tropical cyclone wind speed conversion",
            "WMO wind averaging",
            "风速时距换算",
            "3 秒阵风 换算 10 分钟平均",
            "1 分钟 平均风速",
            "台风 风速 换算",
            "阵风系数",
        ),
        inputs=(
            Param(
                "wind_speed",
                "Known wind speed at 10 m height.",
                unit="m/s",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "averaging_time",
                "Averaging time of the known speed: the length of the gust, or of the mean.",
                kind="choice",
                symbol="τ",
                choices=tuple(SECONDS),
            ),
            Param(
                "reference_period",
                "Period in which the known speed is the highest of its kind. The same as the averaging time for a plain mean.",
                kind="choice",
                symbol="T_0",
                choices=tuple(SECONDS),
            ),
            Param(
                "wanted_averaging_time",
                "Averaging time of the wanted speed.",
                kind="choice",
                symbol="τ'",
                choices=tuple(SECONDS),
            ),
            Param(
                "wanted_reference_period",
                "Period in which the wanted speed is the highest of its kind. The same as the averaging time for a plain mean.",
                kind="choice",
                symbol="T_0'",
                choices=tuple(SECONDS),
            ),
            Param(
                "exposure",
                "Surface: in_land roughly open terrain, off_land offshore wind at a coastline, off_sea onshore wind at a coastline, at_sea more than 20 km offshore.",
                kind="choice",
                choices=tuple(FACTORS),
                default="in_land",
                default_reason="Open terrain, the usual surface of a wind speed for buildings.",
            ),
        ),
        outputs=(
            Output("converted_speed", "Wind speed with the wanted averaging time.", "m/s", "V'"),
            Output("conversion_factor", "Wanted speed divided by the known speed.", "1", "k"),
            Output("mean_speed", "Mean wind speed behind both values.", "m/s", "V_m"),
            Output("gust_factor_known", "Gust factor of the known speed.", "1", "G", True),
            Output("gust_factor_wanted", "Gust factor of the wanted speed.", "1", "G'", True),
        ),
        formulas=("V_(τ,T0) = G_(τ,T0) V_m", "V' = V G'/G, with G = 1 where τ = T_0"),
        assumptions=(
            "The wind is steady over the period, so that the mean does not depend on its length.",
            "The height is 10 m above the surface named.",
        ),
        limitations=(
            "The factors are for tropical cyclones. The Durst curve of ASCE 7 for other storms gives different values.",
            "Fastest-mile speeds and heights other than 10 m are not covered.",
        ),
        sources=(
            Source(
                title="Guidelines for converting between various wind averaging periods in tropical cyclone conditions, WMO/TD-No. 1555",
                publisher="World Meteorological Organization (B. A. Harper, J. D. Kepert, J. D. Ginger)",
                license_status="method_cited",
                year=2010,
                section="Table 1.1",
                note="Gust factors by surface, reference period and gust duration. Read from the edition of 27 August 2010 on the site of the first author; the values for 3 s and 60 s were compared with the conference paper of the same authors (American Meteorological Society, 2008).",
            ),
        ),
        related=("mechanical/L-2015", "mechanical/L-2007", "mechanical/L-4310"),
        formula=_formula,
    )
)
