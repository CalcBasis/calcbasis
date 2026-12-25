"""mechanical/H-5203 — insulation for equipment that runs hot and cold."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import dew_point, positive, saturation_pressure, scope_error, temperature
from ._insulation import BODY, COVER, DIAMETER, HUMIDITY, SURFACE, base_diameter, thickness_for

CALC_ID = "mechanical/H-5203"


def _formula(v, ctx):
    d, h = base_diameter(CALC_ID, v), v["coefficient"]
    hot, near, limit = v["hot_temperature"], v["hot_ambient"], v["surface_limit"]
    if not near < limit < hot:
        raise scope_error(
            CALC_ID, "hot service needs hot_ambient < surface_limit < hot_temperature.", "Check the temperatures."
        )
    cold, air = v["cold_temperature"], v["cold_ambient"]
    dew = dew_point(CALC_ID, v["relative_humidity"] * saturation_pressure(CALC_ID, air))
    lowest = dew + v["dew_margin"]
    if lowest >= air:
        raise scope_error(CALC_ID, "the air is too damp for this margin.", "No thickness keeps the surface dry.")
    if cold >= air:
        raise scope_error(CALC_ID, "cold service is not colder than the air.", "Check the temperatures.")
    kh, kc = v["hot_conductivity"], v["cold_conductivity"]
    for_hot = thickness_for(d, 1000.0 * kh / h * ((hot - near) / (limit - near) - 1.0))
    for_cold = thickness_for(d, max(1000.0 * kc / h * ((air - cold) / (air - lowest) - 1.0), 0.0))
    s = max(for_hot, for_cold)
    path = s / 1000.0 if d is None else (d / 2.0 + s) / 1000.0 * math.log1p(2.0 * s / d)
    outside_hot = near + (hot - near) / (1.0 + h * path / kh)
    outside_cold = air - (air - cold) / (1.0 + h * path / kc)
    return {
        "thickness": s,
        "thickness_hot": for_hot,
        "thickness_cold": for_cold,
        "dew_point": dew,
        "surface_hot": outside_hot,
        "surface_cold": outside_cold,
        "heat_flux_hot": h * (outside_hot - near),
        "heat_flux_cold": h * (air - outside_cold),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Insulation thickness for equipment that runs hot and cold",
        version="1.0.0",
        summary=(
            "Thickness that keeps the surface below its limit in hot service and above the dew point in cold "
            "service, for molecular sieve beds, regenerated dryers, dual temperature water and batch reactors, "
            "and which of the two governs."
        ),
        keywords=(
            "dual temperature insulation thickness",
            "hot and cold service insulation",
            "cyclic service insulation",
            "regenerated dryer insulation",
            "dual service pipe insulation",
            "双温保温厚度",
            "冷热交替设备保温",
            "冷热两用管道保温",
            "分子筛再生保温",
            "双温工况",
        ),
        inputs=(
            BODY,
            DIAMETER,
            SURFACE,
            temperature("hot_temperature", "Temperature in hot service.", "t_h"),
            temperature("hot_ambient", "Air temperature for hot service.", "t_1"),
            temperature("surface_limit", "Highest permitted surface temperature in hot service.", "t_m"),
            positive("hot_conductivity", "Conductivity of the insulation in hot service.", "W/(m*K)", "k_h"),
            temperature("cold_temperature", "Temperature in cold service.", "t_c"),
            temperature("cold_ambient", "Air temperature for cold service.", "t_2"),
            HUMIDITY,
            positive("cold_conductivity", "Conductivity of the insulation in cold service.", "W/(m*K)", "k_c"),
            Param(
                "dew_margin",
                "Distance the surface keeps above the dew point.",
                unit="delta_degC",
                symbol="Δt_d",
                hard_min=0.0,
                hard_max=20.0,
                default=0.0,
                default_reason="surface at the dew point",
            ),
        ),
        outputs=(
            Output("thickness", "Thickness needed.", "mm", "s"),
            Output("thickness_hot", "Thickness for hot service.", "mm", "s_h"),
            Output("thickness_cold", "Thickness for cold service.", "mm", "s_c"),
            Output("dew_point", "Dew point of the air in cold service.", "degC", "t_d"),
            Output("surface_hot", "Surface temperature in hot service with s.", "degC", "t_s1"),
            Output("surface_cold", "Surface temperature in cold service with s.", "degC", "t_s2"),
            Output("heat_flux_hot", "Heat flux at the surface in hot service.", "W/m**2", "q_1"),
            Output("heat_flux_cold", "Heat flux at the surface in cold service, inwards.", "W/m**2", "q_2"),
        ),
        formulas=(
            "X_h = k_h/h·((t_h − t_1)/(t_m − t_1) − 1)",
            "X_c = k_c/h·((t_2 − t_c)/(t_2 − t_d − Δt_d) − 1)",
            "flat: s = X; cylinder: (D/2 + s)·ln(1 + 2·s/D) = X",
            "s = max(s_h, s_c)",
            "t_s1 = t_1 + (t_h − t_1)/(1 + h·X(s)/k_h), t_s2 = t_2 − (t_2 − t_c)/(1 + h·X(s)/k_c)",
            "q_1 = h·(t_s1 − t_1), q_2 = h·(t_2 − t_s2)",
        ),
        assumptions=(
            "Each service lasts long enough to become steady.",
            "The same surface coefficient holds for both services.",
        ),
        limitations=(
            (
                "The insulation has to stand both temperatures and the change between them, and it needs a vapour "
                "barrier that stands the hot surface: see mechanical/H-5202."
            ),
            "Heat stored in the insulation at each change is not counted.",
        ),
        sources=(COVER,),
        related=(
            "mechanical/P-803",
            "mechanical/P-804",
            "mechanical/H-5202",
            "mechanical/H-5102",
        ),
        formula=_formula,
    )
)
