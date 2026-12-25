"""mechanical/M-3116 — least load that keeps the balls or rollers of a bearing rolling."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import need, optional

CALC_ID = "mechanical/M-3116"
NSK = Source(
    title="Rolling Bearings (catalogue E1102m)",
    publisher="NSK",
    license_status="cite_only",
    section="9.5.2 and 9.5.3, equations 9.1 to 9.3, page A198",
    url="https://www.nsk.com/content/dam/nsk/common/catalogs/ctrgPdf/e1102m.pdf",
    note="Minimum axial load of thrust ball bearings and spherical thrust roller bearings.",
)
SKA = Source(
    title="SKT130, Minimum load",
    publisher="Hans Saurer Kugellager AG, October 2025",
    license_status="cite_only",
    section="ball bearings, roller bearings, rules of thumb",
    url="https://www.ska.swiss/fileadmin/user_upload/Technik/Technische_.pdf-Unterlagen/Englisch/SKT130_en_Minimun_load.pdf",
    note="Least ratio of load to static load rating for radial bearings: 0.01 or 1/60. Rules of thumb: 0.01·C for ball "
    "bearings and 0.02·C for roller bearings.",
)
SHARES = {
    "deep_groove_ball": 1.0 / 100.0,
    "angular_contact_ball": 1.0 / 100.0,
    "self_aligning_ball": 1.0 / 100.0,
    "cylindrical_roller": 1.0 / 60.0,
    "needle_roller": 1.0 / 60.0,
    "tapered_roller": 1.0 / 60.0,
    "spherical_roller": 1.0 / 100.0,
    "thrust_ball": 1.0 / 1000.0,
    "spherical_thrust_roller": 1.0 / 1000.0,
}


def _formula(v, ctx):
    kind = v["bearing_kind"]
    rating, load = v["static_load_rating"] * 1e3, v["load"] * 1e3
    least = SHARES[kind] * rating
    if kind == "thrust_ball":
        need(CALC_ID, v, "a thrust ball bearing", "speed", "limiting_speed")
        ratio = v["speed"] / v["limiting_speed"]
        least = max(least, rating / 100.0 * ratio**2)
        if ratio > 1.0:
            ctx.warn("over_speed", "The speed is above the limiting speed for oil. Choose another bearing.")
    out = {"minimum_load": least, "load_ratio": load / least, "missing_load": max(0.0, least - load)}
    if v["dynamic_load_rating"] is not None and "thrust" not in kind:
        out["rule_of_thumb_load"] = (0.01 if "ball" in kind else 0.02) * v["dynamic_load_rating"] * 1e3
    if load < least:
        ctx.warn(
            "too_light",
            f"The lowest load is {load:.4g} N, but the bearing needs {least:.4g} N. Balls or rollers can slide and smear the "
            "raceways. Preload the bearing or take a smaller one.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Minimum load of a rolling bearing against skidding",
        version="1.0.0",
        summary="Least load that a rolling bearing needs so that its balls or rollers roll and do not slide: from the static load "
        "rating for radial bearings, and with the speed for thrust ball bearings.",
        keywords=(
            "bearing minimum load",
            "requisite minimum load",
            "bearing skidding",
            "smearing",
            "minimum axial load thrust bearing",
            "lightly loaded bearing",
            "spring preload thrust bearing",
            "轴承最小载荷",
            "轴承打滑",
            "防打滑",
            "推力轴承最小轴向载荷",
            "轻载轴承",
        ),
        inputs=(
            Param("bearing_kind", "Kind of bearing.", kind="choice", symbol="kind", choices=tuple(SHARES)),
            positive("static_load_rating", "Basic static load rating of the bearing.", "kN", "C_0"),
            Param(
                "load",
                "Lowest load that acts in service: radial for a radial bearing, axial for a thrust bearing.",
                unit="kN",
                symbol="P_low",
                hard_min=0.0,
            ),
            optional("speed", "Highest speed, for a thrust ball bearing.", "rpm", "n"),
            optional(
                "limiting_speed",
                "Limiting speed for oil from the catalogue, for a thrust ball bearing.",
                "rpm",
                "N_max",
            ),
            optional("dynamic_load_rating", "Basic dynamic load rating, for the rule of thumb.", "kN", "C"),
        ),
        outputs=(
            Output("minimum_load", "Least load that the bearing needs.", "N", "F_min"),
            Output("load_ratio", "Lowest load over the least load. It should be 1 or more.", "1", "P_low/F_min"),
            Output("missing_load", "Load that a spring or another preload has to add.", "N", "F_add"),
            Output("rule_of_thumb_load", "Least load by the rule of thumb with the dynamic rating.", "N", "F_C"),
        ),
        formulas=(
            "F_min = C_0/100 (ball bearings, spherical roller bearings)",
            "F_min = C_0/60 (cylindrical, needle and tapered roller bearings)",
            "F_min = max[(C_0/100)·(n/N_max)², C_0/1000] (thrust ball bearings)",
            "F_min = C_0/1000 (spherical thrust roller bearings)",
            "F_C = 0.01·C (radial ball bearings), F_C = 0.02·C (radial roller bearings)",
        ),
        assumptions=(
            "The load acts while the bearing turns at its working speed.",
            "The limits for radial bearings do not depend on the speed or the oil.",
        ),
        limitations=(
            "Makers publish different limits. Some use the speed, the viscosity and the bearing size, which can ask for more. The "
            "value of the maker of your bearing comes first.",
            "For spherical thrust roller bearings one maker asks for 1.25 times the value used here.",
            "Fast starts and stops and thick cold oil need more load.",
        ),
        sources=(NSK, SKA),
        related=("mechanical/M-3215", "mechanical/M-3106", "mechanical/M-3207"),
        formula=_formula,
    )
)
