"""mechanical/M-6403 — rope reeving: rope pull, efficiency and rope speed of a tackle."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._drive import GRAVITY, positive, whole
from ._rope import efficiency
from ._strength import optional

CALC_ID = "mechanical/M-6403"
TACKLE = Source(
    title="Rope forces in a tackle with sheave losses",
    license_status="own_derivation",
    note="Each sheave lowers the rope force by the factor η in the direction of motion. The falls that carry the hook block "
    "therefore have the forces S, S·η, S·η², … when lifting and S, S/η, S/η², … when lowering; their sum is the load. Every "
    "guide sheave between tackle and drum adds one more loss.",
)


def _formula(v, ctx):
    ends = whole(CALC_ID, v["rope_ends"], "the number of rope ends at the drum", 1)
    falls = whole(CALC_ID, v["falls_per_end"], "the number of falls per rope end", 1)
    guides = whole(CALC_ID, v["guide_sheaves"], "the number of guide sheaves", 0)
    eta = v["sheave_efficiency"] / 100.0
    load = (v["load_mass"] + v["hook_mass"]) * GRAVITY / 1e3
    each = load / ends
    lift = each / sum(eta**k for k in range(falls))
    drop = each / sum(eta**-k for k in range(falls))
    pull, hold = lift / eta**guides, drop * eta**guides
    ratio = float(falls)
    out = {
        "rope_pull_lifting": pull,
        "rope_pull_lowering": hold,
        "rope_pull_ideal": each / falls,
        "dead_end_force": lift * eta ** (falls - 1),
        "reeving_ratio": ratio,
        "reeving_efficiency": 100.0 * each / (falls * pull),
        "hoisted_weight": load,
    }
    if v["hook_speed"] is not None:
        out["rope_speed"] = ratio * v["hook_speed"]
        out["drum_power"] = ends * pull * out["rope_speed"] / 60.0
    if v["breaking_force"] is not None:
        out["rope_safety"] = v["breaking_force"] / pull
        if v["required_safety"] is not None and out["rope_safety"] < v["required_safety"]:
            ctx.warn("rope_too_weak", "The safety of the rope is below the required value.")
    if v["required_safety"] is not None:
        out["required_breaking_force"] = v["required_safety"] * pull
    return out


def _count(name: str, text: str, symbol: str, value: float, reason: str) -> Param:
    return Param(name, text, symbol=symbol, default=value, default_reason=reason, hard_min=0.0, hard_max=40.0)


register(
    Calculation(
        id=CALC_ID,
        name="Rope reeving of hoists: rope pull and efficiency",
        version="1.0.0",
        summary="Rope pull at the drum for lifting and lowering with a tackle, its efficiency, the rope speed and the breaking force that "
        "the rope needs.",
        keywords=(
            "reeving",
            "pulley block",
            "block and tackle",
            "rope falls",
            "hoist rope pull",
            "tackle efficiency",
            "滑轮组倍率",
            "滑轮组效率",
            "钢丝绳拉力",
            "起升机构",
        ),
        inputs=(
            positive("load_mass", "Mass of the load.", "kg", "m"),
            Param(
                "hook_mass",
                "Mass of hook block, slings and lifting gear.",
                unit="kg",
                symbol="m_0",
                default=0.0,
                default_reason="part of the load",
                hard_min=0.0,
            ),
            positive(
                "falls_per_end", "Rope falls that carry the hook block, for each rope end at the drum.", None, "i"
            ),
            _count("rope_ends", "Rope ends at the drum: 1, or 2 for a twin drum.", "z", 1.0, "single drum"),
            _count(
                "guide_sheaves",
                "Fixed sheaves between the tackle and the drum.",
                "j",
                0.0,
                "rope runs straight to the drum",
            ),
            efficiency(
                "sheave_efficiency", "Efficiency of one sheave, from the maker or from the crane standard.", "η"
            ),
            optional("hook_speed", "Lifting speed of the hook.", "m/min", "v"),
            optional("breaking_force", "Minimum breaking force of the rope.", "kN", "F_B"),
            optional("required_safety", "Required safety of the rope, from the crane standard.", None, "S"),
        ),
        outputs=(
            Output("rope_pull_lifting", "Rope force at the drum when lifting.", "kN", "F_1"),
            Output("rope_pull_lowering", "Rope force at the drum when lowering.", "kN", "F_2"),
            Output("rope_pull_ideal", "Rope force without losses.", "kN", "F_0"),
            Output("dead_end_force", "Force at the fixed end of the rope when lifting.", "kN", "F_e"),
            Output("reeving_ratio", "Rope speed over hook speed.", "1", "i_0"),
            Output("reeving_efficiency", "Efficiency of tackle and guide sheaves.", "percent", "η_r"),
            Output("hoisted_weight", "Weight of load and hook block.", "kN", "G"),
            Output("rope_speed", "Speed of the rope at the drum.", "m/min", "v_r"),
            Output("drum_power", "Power at the drum when lifting.", "kW", "P"),
            Output("rope_safety", "Breaking force over rope pull when lifting.", "1", "S_1"),
            Output("required_breaking_force", "Breaking force that the rope needs.", "kN", "F_Breq"),
        ),
        formulas=(
            "G = (m + m_0)·g, g = 9.80665 m/s²",
            "F_1 = G/(z·(1 + η + … + η^(i−1))·η^j)",
            "F_2 = G·η^j/(z·(1 + η⁻¹ + … + η^(1−i)))",
            "F_0 = G/(z·i), η_r = F_0/F_1, F_e = F_1·η^(j+i−1)",
            "v_r = i·v, P = z·F_1·v_r",
            "S_1 = F_B/F_1, F_Breq = S·F_1",
        ),
        assumptions=(
            "All falls hang straight down and all sheaves have the same efficiency.",
            "The rope comes to the drum from the hook block or over fixed guide sheaves.",
        ),
        limitations=(
            "Dynamic and acceleration forces are not included; add them to the load.",
            "Falls that slope at the highest hook position carry more by 1/cos of the angle.",
            "The compensating sheave of a twin drum stands still and has no loss.",
        ),
        sources=(TACKLE,),
        related=("mechanical/M-7307", "mechanical/M-6407", "mechanical/M-6406"),
        formula=_formula,
    )
)
