"""mechanical/K-7011 — tipping angle of a mobile crane (EN 13000 annex F)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import GRAVITY, STATICS, positive

CALC_ID = "mechanical/K-7011"
LEAST = {"outriggers": 4.0, "tyres": 4.5, "slow_travel": 4.5, "fast_travel": 5.0}


def _lean(lever, height):
    return math.degrees(math.atan2(lever, height))


def _formula(v, ctx):
    least = LEAST[v["condition"]]
    crane, load = v["crane_mass"], v["load_mass"]
    total = crane + load
    lever = (crane * v["front_lever"] - load * v["load_lever"]) / total
    height = (crane * v["crane_height"] + load * v["head_height"]) / total
    if lever <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the crane tips under this load at rest.",
            hint="Lower load_mass or load_lever, or raise crane_mass or front_lever.",
        )
    front, rear = _lean(lever, height), _lean(v["rear_lever"], v["crane_height"])
    slope = math.tan(math.radians(least))
    most = crane * (v["front_lever"] - v["crane_height"] * slope) / (v["load_lever"] + v["head_height"] * slope)
    rise = math.hypot(lever, height) - height
    out = {
        "centre_lever": lever,
        "centre_height": height,
        "front_angle": front,
        "rear_angle": rear,
        "least_angle": least,
        "largest_load": max(most, 0.0),
        "centre_rise": rise * 1000.0,
        "tipping_energy": total * GRAVITY * rise,
    }
    if front < least - 1e-9:
        ctx.warn("front_angle_small", "The loaded crane has a smaller tipping angle than annex F asks for.")
    if rear < least - 1e-9:
        ctx.warn(
            "rear_angle_small", "The crane without load has a smaller tipping angle to the rear than annex F asks for."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tipping angle of a mobile crane",
        version="1.0.0",
        summary="Tipping angle of a mobile crane with load to the front and without load to the rear, compared with the smallest angles of EN 13000:2004 annex F, and the energy it takes to tip the crane.",
        keywords=(
            "tipping angle mobile crane",
            "dynamic stability mobile crane EN 13000 annex F",
            "energy to tip a crane",
            "流动式起重机 倾翻角",
            "汽车吊 动态稳定 能量法",
            "EN 13000 附录 F 倾翻角",
        ),
        inputs=(
            Param(
                "condition",
                "outriggers: on outriggers, or crawlers at a stand. tyres: on tyres at a stand. "
                "slow_travel: drives with load up to 0.4 m/s. fast_travel: faster.",
                kind="choice",
                choices=("outriggers", "tyres", "slow_travel", "fast_travel"),
                symbol="state",
            ),
            positive("crane_mass", "Mass of the crane with counterweight and jib, without load.", "t", "m_G"),
            positive("front_lever", "Centre of this mass to the tipping line on the load side.", "m", "a"),
            positive("rear_lever", "Centre of this mass to the tipping line on the other side.", "m", "b"),
            positive("crane_height", "Height of this centre above the tipping line.", "m", "h_G"),
            positive("load_mass", "Load with hook block and slings.", "t", "m_Q"),
            positive("load_lever", "Load beyond the tipping line.", "m", "R"),
            positive("head_height", "Height of the top sheaves of the jib above the tipping line.", "m", "H"),
        ),
        outputs=(
            Output("front_angle", "Tipping angle to the front with load.", "deg", "θ_A"),
            Output("rear_angle", "Tipping angle to the rear without load.", "deg", "θ_B"),
            Output("least_angle", "Smallest angle allowed.", "deg", "θ_min"),
            Output("largest_load", "Load at which the front angle just reaches this limit.", "t", "m_max"),
            Output("centre_lever", "Common centre of crane and load to the front tipping line.", "m", "x_S"),
            Output("centre_height", "Height of the common centre.", "m", "h_S"),
            Output("centre_rise", "Rise of the common centre until the crane tips.", "mm", "Δh"),
            Output("tipping_energy", "Energy that tips the loaded crane.", "kJ", "E"),
        ),
        formulas=(
            "x_S = (m_G·a − m_Q·R)/(m_G + m_Q), h_S = (m_G·h_G + m_Q·H)/(m_G + m_Q)",
            "tan θ_A = x_S/h_S, tan θ_B = b/h_G",
            "θ_A ≥ θ_min, θ_B ≥ θ_min, θ_min = 4.0° (outriggers), 4.5° (tyres, slow travel), 5.0° (fast travel)",
            "m_max = m_G·(a − h_G·tan θ_min)/(R + H·tan θ_min)",
            "Δh = √(x_S² + h_S²) − h_S, E = (m_G + m_Q)·g·Δh",
        ),
        assumptions=(
            "The load counts as a mass at the top sheaves of the jib, as annex F asks.",
            "The crane stands level and is stiff. The tipping line stays where it is.",
        ),
        limitations=(
            "Follows EN 13000:2004, which has been replaced. The newer edition was not read, so compare with it before use.",
            "This check comes on top of the static stability check with load factors. It does not replace it.",
            "The rear angle uses the crane without load in the same jib position. The steepest jib is often worse.",
            "Soft ground, bending of the jib and wind lower the real angle.",
        ),
        sources=(
            Source(
                title="EN 13000:2004, Cranes: Mobile cranes",
                publisher="European Committee for Standardization",
                license_status="method_cited",
                year=2004,
                section="annex F, table F.1",
                url="https://law.resource.org/pub/us/cfr/ibr/003/bs.en-13000.2004.pdf",
                note="Smallest tipping angles, and the load placed at the top sheaves. Read in the British adoption.",
            ),
            STATICS,
        ),
        related=("mechanical/K-7003", "mechanical/K-7001", "mechanical/K-7009", "mechanical/K-6001"),
        formula=_formula,
    )
)
