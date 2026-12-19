"""mechanical/G-8203 — GB 50017 transverse force from crane sway at each wheel."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8203"

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="3.3.2, expression (3.3.2)",
    note="For the strength and stability of heavy-duty crane girders or crane trusses, their surge "
    "structures and the connections, a transverse force from crane sway is taken at each wheel: "
    "H_k = α·P_k,max with α = 0.1 for a soft-hook crane, 0.15 for a grab or magnet crane and 0.2 for a "
    "hard-hook crane. It need not be combined with the transverse crane load of the loading code. Method "
    "cited; text not reproduced. Checked against a public online copy of the text of GB 50017-2017 on "
    "2026-12-19.",
)

FACTORS = {"soft_hook": 0.1, "grab_or_magnet": 0.15, "hard_hook": 0.2}


def sway_force(crane: str, wheel_load: float) -> float:
    return FACTORS[crane] * wheel_load


def _formula(v, ctx):
    force = sway_force(v["crane"], v["wheel_load"])
    out = {"factor": FACTORS[v["crane"]], "sway_force": force}
    if v["braking_force"] is not None:
        out["governing_force"] = max(force, v["braking_force"])
        out["sway_governs"] = 1.0 if force >= v["braking_force"] else 0.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Crane sway (rail-jamming) transverse force at a wheel (GB 50017)",
        version="1.0.0",
        summary=(
            "Characteristic transverse horizontal force at each wheel from sway of a heavy-duty crane per "
            "GB 50017 clause 3.3.2, with an optional comparison against the transverse braking force of the "
            "loading code, since the two are not combined."
        ),
        keywords=(
            "GB 50017 crane sway force",
            "crane rail jamming lateral force heavy duty",
            "crane girder transverse horizontal force wheel",
            "hard hook soft hook crane alpha",
            "吊车卡轨力",
            "吊车摇摆力 横向水平力",
            "重级工作制吊车梁",
            "硬钩 软钩 抓斗 磁盘 起重机",
        ),
        inputs=(
            Param(
                "crane",
                "Crane type: soft hook, grab or magnet, or hard hook.",
                kind="choice",
                choices=tuple(FACTORS),
            ),
            Param(
                "wheel_load",
                "Characteristic maximum wheel load of the crane.",
                unit="kN",
                symbol="P_k,max",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "braking_force",
                "Characteristic transverse braking force per wheel from the loading code, for comparison.",
                unit="kN",
                symbol="T_k",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("sway_force", "Characteristic transverse sway force at each wheel.", "kN", "H_k"),
            Output("factor", "Factor for the crane type.", "1", "α"),
            Output("governing_force", "Larger of the sway force and the braking force.", "kN", "H_max"),
            Output("sway_governs", "1 when the sway force is not less than the braking force, otherwise 0.", "1", "s"),
        ),
        formulas=(
            "H_k = α·P_k,max",
            "α = 0.1 (soft hook), 0.15 (grab or magnet), 0.2 (hard hook)",
        ),
        assumptions=(
            "The crane is of heavy duty (working classes A6 to A8).",
            "The sway force acts at every wheel and is not combined with the transverse braking force.",
        ),
        limitations=(
            "It applies to the strength and stability of crane girders, crane trusses, surge structures and "
            "their connections, not to the frame analysis.",
            "The transverse braking force of GB 50009 is an input, not calculated here.",
            "Load factors and dynamic factors are not applied.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-8205",),
        formula=_formula,
    )
)
