"""mechanical/G-8010 — wind-induced comfort of tall steel buildings: top acceleration limits and the vortex check of
cylindrical buildings, JGJ 99-2015 clauses 3.5.5 and 3.5.6."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8010"
LIMITS = {"residential": 0.20, "office_hotel": 0.28}
HEIGHT_REQUIRED = 150.0

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

JGJ_99 = Source(
    title="JGJ 99-2015, Technical specification for steel structure of tall buildings (高层民用建筑钢结构技术规程)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="3.5.5 (table 3.5.5) and 3.5.6 (3.5.6-1 to -3), with the commentary",
    note="Buildings 150 m or taller: the largest along-wind and across-wind accelerations at the top under the "
    "10-year wind of GB 50009 shall not exceed 0.20 m/s² (residences, apartments) or 0.28 m/s² (offices, hotels); "
    "damping ratio 0.01 to 0.015 for steel (commentary: 0.015 below 100 m, 0.01 above). Cylindrical buildings: "
    "v_n < v_cr with v_cr = 5·D/T_1 and v_n = 40·√(μ_z·w_0), otherwise across-wind vortex shedding tests or more "
    "stiffness. Method cited; text not reproduced. Checked against a public online copy of JGJ 99-2015 on "
    "2026-12-21.",
)


def _formula(v, ctx):
    limit = LIMITS[v["occupancy"]]
    out = {"acceleration_limit": limit, "check_required": 1.0 if v["height"] >= HEIGHT_REQUIRED else 0.0}
    worst = None
    for key, name in (("along_wind_acceleration", "along_ratio"), ("across_wind_acceleration", "across_ratio")):
        if v[key] is not None:
            out[name] = v[key] / limit
            worst = max(worst or 0.0, out[name])
    if worst is not None and worst > 1.0:
        ctx.warn("comfort_exceeded", f"The top acceleration is {worst:.2f} times the limit of {limit} m/s².")
    if out["check_required"] == 0.0:
        ctx.warn("below_150_m", "Clause 3.5.5 requires the wind comfort check for buildings 150 m or taller only.")
    if v["diameter"] is not None:
        out["critical_speed"] = 5.0 * v["diameter"] / v["period"]
        out["top_speed"] = 40.0 * math.sqrt(v["height_factor"] * v["basic_pressure"])
        out["speed_ratio"] = out["top_speed"] / out["critical_speed"]
        if out["speed_ratio"] >= 1.0:
            ctx.warn(
                "vortex_resonance",
                "The top wind speed is not below the critical speed: run across-wind vortex shedding tests or stiffen "
                "the building (3.5.6).",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wind comfort of tall steel buildings: top acceleration limits and cylinder vortex check (JGJ 99)",
        version="1.0.0",
        summary=(
            "Checks the wind-induced comfort of a tall steel building by JGJ 99-2015: top along-wind and across-wind "
            "accelerations under the 10-year wind against 0.20 m/s² for residences or 0.28 m/s² for offices and "
            "hotels (required from 150 m), and, for cylindrical buildings, the top wind speed 40·√(μ_z·w_0) against "
            "the critical vortex speed 5·D/T_1."
        ),
        keywords=(
            "tall building wind comfort",
            "top acceleration limit",
            "across-wind vortex cylindrical building",
            "风振舒适度",
            "顶点加速度限值",
            "高层钢结构 舒适度",
            "圆筒形建筑 临界风速",
        ),
        inputs=(
            Param(
                "occupancy",
                "Use of the building: residence or apartment, or office or hotel.",
                kind="choice",
                choices=tuple(LIMITS),
            ),
            Param("height", "Height of the building.", unit="m", symbol="H", **_POS),
            Param(
                "along_wind_acceleration",
                "Largest along-wind acceleration at the top under the 10-year wind, from GB 50009 or a wind tunnel.",
                unit="m/s**2",
                symbol="a_D",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "across_wind_acceleration",
                "Largest across-wind acceleration at the top under the 10-year wind.",
                unit="m/s**2",
                symbol="a_L",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "diameter",
                "Diameter of a cylindrical building, for the vortex check.",
                unit="m",
                symbol="D",
                required=False,
                **_POS,
            ),
            Param(
                "period",
                "Fundamental period of the building.",
                unit="s",
                symbol="T_1",
                default=1.0,
                default_reason="placeholder; enter the period when checking a cylindrical building",
                **_POS,
            ),
            Param(
                "height_factor",
                "Exposure factor μ_z at the top, from GB 50009.",
                symbol="μ_z",
                default=1.0,
                default_reason="placeholder; enter the value when checking a cylindrical building",
                **_POS,
            ),
            Param(
                "basic_pressure",
                "Basic wind pressure w_0 from GB 50009, in kN/m².",
                symbol="w_0",
                default=0.5,
                default_reason="placeholder; enter the value when checking a cylindrical building",
                **_POS,
            ),
        ),  # fmt: skip
        outputs=(
            Output("along_ratio", "a_D over the limit.", "1"),
            Output("across_ratio", "a_L over the limit.", "1"),
            Output("acceleration_limit", "a_lim of table 3.5.5.", "m/s**2", "a_lim"),
            Output("check_required", "1 if the building is 150 m or taller.", "1"),
            Output("speed_ratio", "v_n/v_cr, below 1.", "1"),
            Output("top_speed", "v_n = 40·√(μ_z·w_0).", "m/s", "v_n"),
            Output("critical_speed", "v_cr = 5·D/T_1.", "m/s", "v_cr"),
        ),  # fmt: skip
        formulas=(
            "a ≤ a_lim = 0.20 m/s² (residence, apartment),  0.28 m/s² (office, hotel)",
            "v_n < v_cr,   v_cr = 5·D/T_1,   v_n = 40·√(μ_z·w_0)",
        ),
        assumptions=(
            "Accelerations are computed by the user under the 10-year wind with damping 0.01 to 0.015.",
            "w_0 is entered in kN/m², as in the expression of the clause.",
        ),
        limitations=(
            "No acceleration is calculated: GB 50009 appendix J or a wind tunnel test gives it.",
            "The vortex check covers only cylindrical buildings.",
        ),
        sources=(JGJ_99,),
        related=("mechanical/G-8110", "mechanical/G-9403"),
        formula=_formula,
    )
)
