"""mechanical/K-1408 — gust speed and wind pressure over the height for mobile cranes, EN 13000."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Source, register

from ._common import STATICS, optional_zero, positive

CALC_ID = "mechanical/K-1408"


def _formula(v, ctx):
    mean, top, foot = v["mean_speed"], v["top_height"], v["foot_height"]
    if foot >= top:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the jib foot must be below the jib head.",
            hint="Lower foot_height or raise top_height.",
        )

    def rise(z):
        return (z / 10.0) ** 0.14 + 0.4

    def area(z):  # integral of rise² over z
        x = z / 10.0
        return 10.0 * (x**1.28 / 1.28 + 0.8 * x**1.14 / 1.14 + 0.16 * x)

    def first(z):  # integral of z·rise² over z
        x = z / 10.0
        return 100.0 * (x**2.28 / 2.28 + 0.8 * x**2.14 / 2.14 + 0.08 * x**2)

    gust = rise(top) * mean
    pressure = 0.625 * gust**2
    out = {
        "gust_speed": gust,
        "pressure": pressure,
        "gust_10": 1.4 * mean,
        "pressure_10": 0.625 * (1.4 * mean) ** 2,
        "speed_ratio": rise(top),
    }
    if v["gust_limit"] is not None:
        out["permitted_mean_speed"] = v["gust_limit"] / rise(top)
        out["permitted_gust_10"] = 1.4 * out["permitted_mean_speed"]
        if gust > v["gust_limit"] * (1.0 + 1e-9):
            ctx.warn(
                "too_windy", "The gust at the top is above the permitted speed. Do not work with this configuration."
            )
    if v["jib_area"] is not None:
        face = v["jib_area"] * v["jib_coefficient"] / 1000.0
        high = top - foot
        exact = 0.625 * mean**2 * face * (area(top) - area(foot)) / high
        turn = 0.625 * mean**2 * face * (first(top) - first(foot)) / high - exact * foot
        out |= {
            "jib_force_simple": pressure * face,
            "jib_force": exact,
            "jib_moment": turn,
            "saving": 100.0 * (1.0 - exact / (pressure * face)),
        }
    if v["load_mass"] is not None:
        out["load_force"] = pressure * v["load_area_ratio"] * v["load_coefficient"] * v["load_mass"] / 1000.0
        if v["load_area_ratio"] * v["load_coefficient"] > 1.2 * (1.0 + 1e-9):
            ctx.warn(
                "large_sail",
                "Area times coefficient of the load is above 1.2 m² per tonne. The standard asks for a special check of such loads.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gust speed over the height for mobile cranes (EN 13000)",
        version="1.0.0",
        summary="Three-second gust and wind pressure at the top of a mobile crane from the mean wind of the weather report, the mean wind at which work must stop, and wind forces on jib and load.",
        keywords=(
            "mobile crane wind speed at boom tip",
            "3 second gust height EN 13000",
            "weather forecast wind crane jib height",
            "permitted wind speed mobile crane",
            "流动式起重机 阵风 风速 高度",
            "三秒阵风 风压 臂头",
            "天气预报 风力 吊车 能否作业",
        ),
        inputs=(
            positive(
                "mean_speed",
                "Mean wind speed over 10 minutes at 10 m height, as in weather reports.",
                "m/s",
                "v_m",
                hard_max=60.0,
            ),
            positive("top_height", "Height of the highest point, often the jib head.", "m", "z", hard_max=250.0),
            positive(
                "gust_limit", "Permitted gust speed at the top from the load chart.", "m/s", "v_a", required=False
            ),
            optional_zero("foot_height", "Height of the jib foot.", "m", "z_0", "jib from the ground up"),
            positive(
                "jib_area",
                "Side area of the jib in the wind, spread evenly over its height.",
                "m**2",
                "A",
                required=False,
            ),
            positive(
                "jib_coefficient",
                "Force coefficient of the jib.",
                "1",
                "c_f",
                default=1.2,
                default_reason="example, enter the value of your jib",
            ),
            positive("load_mass", "Mass of the load.", "t", "m_Q", required=False),
            positive(
                "load_area_ratio",
                "Wind area of the load for each tonne.",
                "m**2/t",
                "a_Q",
                default=1.0,
                default_reason="1.2 m²/t with the force coefficient 1.2 inside, so 1.0 m²/t",
            ),
            positive(
                "load_coefficient",
                "Force coefficient of the load.",
                "1",
                "c_Q",
                default=1.2,
                default_reason="note 1 of clause 4.1.2.2.2",
            ),
        ),
        outputs=(
            Output("gust_speed", "Gust of 3 seconds at the top.", "m/s", "v_z"),
            Output("pressure", "Wind pressure at the top.", "Pa", "q_z"),
            Output("gust_10", "Gust at 10 m height.", "m/s", "v_10"),
            Output("pressure_10", "Wind pressure at 10 m height.", "Pa", "q_10"),
            Output("speed_ratio", "Gust at the top over the mean wind.", "1", "k_z"),
            Output("permitted_mean_speed", "Mean wind at 10 m at which the gust reaches the limit.", "m/s", "v_mp"),
            Output("permitted_gust_10", "Gust at 10 m at the same moment.", "m/s", "v_p10"),
            Output("jib_force_simple", "Wind on the jib with the top pressure everywhere.", "kN", "F_s"),
            Output("jib_force", "Wind on the jib with the pressure of each height.", "kN", "F_J"),
            Output("jib_moment", "Its moment about the level of the jib foot.", "kN*m", "M_J"),
            Output("saving", "Part that the finer calculation saves.", "percent", "κ"),
            Output("load_force", "Wind on the load, at the height of the top.", "kN", "F_Q"),
        ),
        formulas=(
            "v_z = k_z·v_m, k_z = (z/10)^0.14 + 0.4, q_z = 0.625·v_z²",
            "v_10 = 1.4·v_m, v_mp = v_a/k_z, v_p10 = 1.4·v_mp",
            "F_s = q_z·c_f·A, κ = 1 − F_J/F_s",
            "F_J = [c_f·A/(z − z_0)]·∫ q(ζ) dζ from z_0 to z",
            "M_J = [c_f·A/(z − z_0)]·∫ q(ζ)·(ζ − z_0) dζ from z_0 to z",
            "F_Q = q_z·c_Q·a_Q·m_Q",
        ),
        assumptions=(
            "The wind blows level and square to the jib plane.",
            "The area of the jib is spread evenly between foot and head.",
        ),
        limitations=(
            "Weather reports give a mean wind over open land. Between buildings, on a coast or on a hill it can be stronger.",
            "The permitted speed belongs to one configuration. Take it from the load chart.",
            "Watch the wind gauge at the jib head. Thunderstorms bring gusts that no mean value shows.",
            "The standard allows the finer calculation in steps of 10 m. This page adds the pressure up without steps.",
        ),
        sources=(
            Source(
                title="EN 13000:2004, Cranes: Mobile cranes",
                publisher="CEN",
                license_status="method_cited",
                year=2004,
                section="clause 4.1.2.2 and annex N",
                url="https://law.resource.org/pub/us/cfr/ibr/003/bs.en-13000.2004.pdf",
                note="Gust over the height, pressure, and wind area of the load.",
            ),
            STATICS,
        ),
        related=(
            "mechanical/K-1401",
            "mechanical/K-1406",
            "mechanical/K-7012",
            "mechanical/K-7003",
        ),
        formula=_formula,
    )
)
