"""mechanical/K-7012 — slope of the ground and release of the load for a mobile crane."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import STATICS, optional_zero, positive

CALC_ID = "mechanical/K-7012"
LEAST = {"outriggers": 0.5, "tyres": 1.0, "crawlers": 1.0}


def _formula(v, ctx):
    slope = math.atan(v["slope"] / 100.0)
    c, s = math.cos(slope), math.sin(slope)
    crane, height, load = v["crane_mass"], v["crane_height"], v["load_mass"]
    front, rear, reach, head = v["front_lever"], v["rear_lever"], v["load_lever"] + v["extra_radius"], v["head_height"]
    hold, arm = front * c - height * s, reach * c + head * s
    if hold <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the crane tips on this slope without any load.",
            hint="Check slope, crane_height and front_lever.",
        )
    level, tilted = crane * front / v["load_lever"], crane * hold / arm
    lever = crane * front - load * reach
    out = {
        "level_tipping_load": level,
        "slope_tipping_load": tilted,
        "loss": 100.0 * (1.0 - tilted / level),
        "level_ratio": level / load,
        "slope_ratio": tilted / load,
        "radius_growth": arm - v["load_lever"],
        "release_force": v["release_share"] / 100.0 * load,
    }
    if lever > 0.0:
        out["tipping_slope"] = 100.0 * lever / (crane * height + load * head)
    back = rear * c - height * s
    lift = out["release_force"] * ((reach + front + rear) * c - head * s)
    out["rear_hold"] = crane * back
    if lift > 0.0:
        out["release_ratio"] = crane * back / lift
        if out["release_ratio"] < 1.0:
            ctx.warn("tips_back", "The crane can tip to the rear when the load is suddenly released.")
    if tilted < load:
        ctx.warn("tips", "The crane tips with this load on the slope.")
    if v["slope"] < LEAST[v["support"]] - 1e-12:
        ctx.warn(
            "slope_too_small",
            "EN 13000 asks for at least 0.5 percent on outriggers and 1 percent on tyres or crawlers.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Mobile crane on a slope",
        version="1.0.0",
        summary="Loss of tipping load of a mobile crane when the ground slopes or the jib bends, the slope at which it tips, and its safety to the rear when the load is suddenly released, with the minimum values of EN 13000:2004.",
        keywords=(
            "mobile crane out of level capacity loss",
            "mobile crane on slope tipping load",
            "sudden release of load backward tipping",
            "流动式起重机 坡度 倾翻载荷",
            "汽车吊 不水平 起重量 降低",
            "突然卸载 后倾",
        ),
        inputs=(
            Param(
                "support",
                "What the crane stands on.",
                kind="choice",
                choices=("outriggers", "tyres", "crawlers"),
                symbol="state",
            ),
            Param(
                "slope",
                "Slope toward the load, 1 for 1 m in 100 m.",
                unit="percent",
                symbol="i",
                hard_min=0.0,
                hard_max=30.0,
            ),
            positive("crane_mass", "Mass of the crane with counterweight and jib.", "t", "m_G"),
            positive("front_lever", "Centre of this mass to the tipping line on the load side.", "m", "a"),
            positive("rear_lever", "Centre of this mass to the tipping line on the other side.", "m", "b"),
            positive("crane_height", "Height of this centre above the ground.", "m", "h_G"),
            positive("load_mass", "Load with hook block.", "t", "m_Q"),
            positive("load_lever", "Load beyond the tipping line on level ground.", "m", "R"),
            positive("head_height", "Height of the jib head above the ground.", "m", "H"),
            optional_zero("extra_radius", "Growth of the radius because the jib bends.", "m", "ΔR", "stiff jib"),
            Param(
                "release_share",
                "Upward force at a sudden release, in percent of the load.",
                unit="percent",
                symbol="k",
                default=10.0,
                default_reason="smallest value of EN 13000 clause 4.1.2.6.2",
                hard_min=0.0,
                hard_max=100.0,
            ),
        ),
        outputs=(
            Output("slope_tipping_load", "Tipping load on the slope.", "t", "m_i"),
            Output("level_tipping_load", "Tipping load on level ground with a stiff jib.", "t", "m_0"),
            Output("loss", "Loss of tipping load.", "percent", "κ"),
            Output("slope_ratio", "Tipping load on the slope over the load.", "1", "ν_i"),
            Output("level_ratio", "Tipping load on level ground over the load.", "1", "ν_0"),
            Output("radius_growth", "Growth of the level distance from tipping line to load.", "m", "Δx"),
            Output("tipping_slope", "Slope at which the crane tips with this load.", "percent", "i_k"),
            Output("release_force", "Upward force at the release, as a mass.", "t", "m_r"),
            Output("rear_hold", "Moment of the crane against tipping to the rear, slope to the rear.", "t*m", "M_r"),
            Output("release_ratio", "This moment over the moment of the upward force.", "1", "ν_r"),
        ),
        formulas=(
            "tan β = i/100, R_1 = R + ΔR",
            "m_0 = m_G·a/R, m_i = m_G·(a·cos β − h_G·sin β)/(R_1·cos β + H·sin β)",
            "κ = 1 − m_i/m_0, ν_0 = m_0/m_Q, ν_i = m_i/m_Q, Δx = R_1·cos β + H·sin β − R",
            "i_k = 100·(m_G·a − m_Q·R_1)/(m_G·h_G + m_Q·H)",
            "m_r = k·m_Q, M_r = m_G·(b·cos β − h_G·sin β)",
            "ν_r = M_r/{m_r·[(R_1 + a + b)·cos β − H·sin β]}",
        ),
        assumptions=(
            "The load hangs plumb from the jib head and does not swing.",
            "For the release the slope goes to the rear, and the crane has no other load.",
            "Outriggers, tyres and ground are stiff.",
        ),
        limitations=(
            "Follows EN 13000:2004, which has been replaced. The newer edition was not read, so compare with it before use.",
            "Load charts are for a crane that stands level within the limits of its maker. Do not use this page to go beyond them.",
            "Slewing on a slope also loads the slewing gear and pulls the load to the low side.",
            "Soft ground can sink under the loaded outrigger and make the slope larger during the lift.",
        ),
        sources=(
            Source(
                title="EN 13000:2004, Cranes: Mobile cranes",
                publisher="European Committee for Standardization",
                license_status="method_cited",
                year=2004,
                section="clauses 4.1.2.6.1 and 4.1.2.6.2",
                url="https://law.resource.org/pub/us/cfr/ibr/003/bs.en-13000.2004.pdf",
                note="Smallest side slopes, and the upward force at a sudden release. Read in the British adoption.",
            ),
            STATICS,
        ),
        related=("mechanical/K-7011", "mechanical/K-7003", "mechanical/K-6001", "mechanical/K-6010"),
        formula=_formula,
    )
)
